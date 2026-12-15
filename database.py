import sqlite3
from datetime import datetime

DB_NAME = "greenledger.db"
MONTHLY_TARGET_KG = 100.0
BIN_PICKUP_THRESHOLD_KG = 50.0  # Threshold before HR schedules MPSepang

# CO2e saved (kg CO2 per kg recycled)
CO2_FACTORS = {
    "PC": 1.2,   # Paper & Cardboard
    "P": 1.5,    # Plastics
    "MG": 2.1,   # Metal & Glass
    "OEW": 3.0   # Office E-Waste
}


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Creates waste_logs and pickup_schedules tables (with safe column upgrades if upgrading an existing DB)."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS waste_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_name TEXT NOT NULL,
            department_code TEXT NOT NULL,
            category_code TEXT NOT NULL,
            weight_kg REAL NOT NULL,
            waste_condition TEXT NOT NULL,
            classification_status TEXT NOT NULL,
            disposal_instruction TEXT NOT NULL,
            co2_saved_kg REAL NOT NULL,
            logged_at TEXT NOT NULL,
            verification_status TEXT NOT NULL DEFAULT 'Pending Verification',
            verified_by TEXT,
            verified_at TEXT,
            collection_status TEXT NOT NULL DEFAULT 'Uncollected',
            pickup_id INTEGER
        )
    """)

    # Safely add new workflow columns if an older greenledger.db already exists
    existing_cols = {row["name"] for row in cursor.execute("PRAGMA table_info(waste_logs)").fetchall()}
    migrations = [
        ("verification_status", "TEXT NOT NULL DEFAULT 'Pending Verification'"),
        ("verified_by", "TEXT"),
        ("verified_at", "TEXT"),
        ("collection_status", "TEXT NOT NULL DEFAULT 'Uncollected'"),
        ("pickup_id", "INTEGER"),
    ]
    for col_name, col_def in migrations:
        if col_name not in existing_cols:
            cursor.execute(f"ALTER TABLE waste_logs ADD COLUMN {col_name} {col_def}")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pickup_schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            collector_name TEXT NOT NULL,
            pickup_date TEXT NOT NULL,
            pickup_slot TEXT NOT NULL,
            total_weight_kg REAL NOT NULL,
            category_summary TEXT NOT NULL,
            scheduled_by TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Scheduled',
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def save_waste_log(employee_name, department_code, category_code, weight_kg,
                   waste_condition, classification_status, disposal_instruction):
    """Saves a worker's kiosk waste log as 'Pending Verification' for Facility Management."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if classification_status in ("Recyclable", "Prep Required - Rinse", "E-Waste Collection"):
        factor = CO2_FACTORS.get(category_code, 1.0)
        co2_saved = round(weight_kg * factor, 2)
        collection_status = "Uncollected"
    else:
        co2_saved = 0.0
        collection_status = "General Waste"

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO waste_logs (
            employee_name, department_code, category_code, weight_kg,
            waste_condition, classification_status, disposal_instruction,
            co2_saved_kg, logged_at, verification_status, collection_status
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pending Verification', ?)
    """, (
        employee_name,
        department_code,
        category_code,
        weight_kg,
        waste_condition,
        classification_status,
        disposal_instruction,
        co2_saved,
        timestamp,
        collection_status
    ))
    conn.commit()
    conn.close()
    return timestamp, co2_saved


def verify_waste_log(log_id, verifier_role="Facility Management"):
    """Facility Management verifies physical recyclable item before HR cross-checks."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE waste_logs
        SET verification_status = 'Verified',
            verified_by = ?,
            verified_at = ?
        WHERE id = ?
    """, (verifier_role, timestamp, log_id))
    conn.commit()
    conn.close()


def verify_all_pending(verifier_role="Facility Management"):
    """Batch-verifies all currently pending logs."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE waste_logs
        SET verification_status = 'Verified',
            verified_by = ?,
            verified_at = ?
        WHERE verification_status = 'Pending Verification'
    """, (verifier_role, timestamp))
    updated = cursor.rowcount
    conn.commit()
    conn.close()
    return updated


def get_bin_capacity_status():
    """Calculates uncollected recyclable stock (Pending vs Verified) for HR & Facility Management."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COALESCE(SUM(CASE WHEN verification_status = 'Verified' THEN weight_kg ELSE 0 END), 0) AS verified_kg,
            COALESCE(SUM(CASE WHEN verification_status = 'Pending Verification' THEN weight_kg ELSE 0 END), 0) AS pending_kg,
            COALESCE(SUM(CASE WHEN verification_status = 'Verified' THEN 1 ELSE 0 END), 0) AS verified_count,
            COALESCE(SUM(CASE WHEN verification_status = 'Pending Verification' THEN 1 ELSE 0 END), 0) AS pending_count
        FROM waste_logs
        WHERE classification_status != 'Not Recyclable'
          AND collection_status = 'Uncollected'
    """)
    totals = cursor.fetchone()

    cursor.execute("""
        SELECT
            category_code,
            ROUND(COALESCE(SUM(CASE WHEN verification_status = 'Verified' THEN weight_kg ELSE 0 END), 0), 2) AS verified_kg,
            ROUND(COALESCE(SUM(CASE WHEN verification_status = 'Pending Verification' THEN weight_kg ELSE 0 END), 0), 2) AS pending_kg
        FROM waste_logs
        WHERE classification_status != 'Not Recyclable'
          AND collection_status = 'Uncollected'
        GROUP BY category_code
    """)
    cat_rows = {row["category_code"]: row for row in cursor.fetchall()}
    conn.close()

    verified_kg = round(totals["verified_kg"], 2)
    pending_kg = round(totals["pending_kg"], 2)
    total_uncollected_kg = round(verified_kg + pending_kg, 2)
    fill_pct = min(round((verified_kg / BIN_PICKUP_THRESHOLD_KG) * 100, 1), 100.0) if BIN_PICKUP_THRESHOLD_KG > 0 else 0.0

    category_breakdown = {}
    for code in ("PC", "P", "MG", "OEW"):
        row = cat_rows.get(code)
        category_breakdown[code] = {
            "verified_kg": row["verified_kg"] if row else 0.0,
            "pending_kg": row["pending_kg"] if row else 0.0
        }

    return {
        "verified_kg": verified_kg,
        "pending_kg": pending_kg,
        "total_uncollected_kg": total_uncollected_kg,
        "verified_count": totals["verified_count"],
        "pending_count": totals["pending_count"],
        "threshold_kg": BIN_PICKUP_THRESHOLD_KG,
        "fill_pct": fill_pct,
        "is_pickup_ready": verified_kg >= BIN_PICKUP_THRESHOLD_KG,
        "category_breakdown": category_breakdown
    }


def schedule_pickup(collector_name, pickup_date, pickup_slot, scheduled_by="HR"):
    """
    HR schedules MPSepang (for PC, P, MG) or DOE E-Waste Contractor (for OEW)
    using verified uncollected logs, then marks those logs as 'Collected'.
    """
    conn = get_connection()
    cursor = conn.cursor()

    if collector_name == "DOE-Licensed E-Waste Collector":
        cat_clause = "category_code = 'OEW'"
    else:
        cat_clause = "category_code IN ('PC', 'P', 'MG')"

    cursor.execute(f"""
        SELECT id, category_code, weight_kg
        FROM waste_logs
        WHERE classification_status != 'Not Recyclable'
          AND verification_status = 'Verified'
          AND collection_status = 'Uncollected'
          AND {cat_clause}
    """)
    eligible_logs = cursor.fetchall()

    if not eligible_logs:
        conn.close()
        return False, "No verified uncollected logs available for this collector."

    total_weight = round(sum(row["weight_kg"] for row in eligible_logs), 2)
    cat_totals = {}
    for row in eligible_logs:
        c = row["category_code"]
        cat_totals[c] = round(cat_totals.get(c, 0.0) + row["weight_kg"], 2)

    cat_summary = ", ".join(f"{k}: {v} kg" for k, v in cat_totals.items())
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        INSERT INTO pickup_schedules (
            collector_name, pickup_date, pickup_slot, total_weight_kg,
            category_summary, scheduled_by, status, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, 'Scheduled', ?)
    """, (
        collector_name,
        pickup_date,
        pickup_slot,
        total_weight,
        cat_summary,
        scheduled_by,
        created_at
    ))
    pickup_id = cursor.lastrowid

    log_ids = [(pickup_id, row["id"]) for row in eligible_logs]
    cursor.executemany("""
        UPDATE waste_logs
        SET collection_status = 'Collected',
            pickup_id = ?
        WHERE id = ?
    """, log_ids)

    conn.commit()
    conn.close()
    return True, f"Pickup #{pickup_id} scheduled with {collector_name} for {pickup_date} ({pickup_slot}) — {total_weight} kg ({cat_summary})."


def complete_pickup(pickup_id):
    """Marks a scheduled pickup as Completed after collection."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE pickup_schedules SET status = 'Completed' WHERE id = ?", (pickup_id,))
    conn.commit()
    conn.close()


def get_pickup_schedules():
    """Returns all scheduled and completed municipal/contractor pickups."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM pickup_schedules ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_company_stats():
    """Calculates all-time ESG stats, SMART goal progress, rejection count, and department leaderboard."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            COUNT(*) AS total_logs,
            COALESCE(SUM(CASE WHEN classification_status != 'Not Recyclable' THEN weight_kg ELSE 0 END), 0) AS recycled_kg,
            COALESCE(SUM(CASE WHEN classification_status = 'Not Recyclable' THEN 1 ELSE 0 END), 0) AS rejected_logs,
            COALESCE(SUM(co2_saved_kg), 0) AS total_co2_saved
        FROM waste_logs
    """)
    summary = cursor.fetchone()

    cursor.execute("""
        SELECT 
            department_code,
            COUNT(*) AS dept_logs,
            ROUND(COALESCE(SUM(CASE WHEN classification_status != 'Not Recyclable' THEN weight_kg ELSE 0 END), 0), 2) AS dept_kg
        FROM waste_logs
        GROUP BY department_code
        ORDER BY dept_kg DESC, dept_logs DESC
    """)
    dept_leaderboard = cursor.fetchall()

    cursor.execute("""
        SELECT id, employee_name, department_code, category_code, weight_kg,
               classification_status, verification_status, collection_status,
               co2_saved_kg, logged_at
        FROM waste_logs
        ORDER BY id DESC
        LIMIT 8
    """)
    recent_logs = cursor.fetchall()
    conn.close()

    recycled_kg = round(summary["recycled_kg"], 2)
    target_pct = min(round((recycled_kg / MONTHLY_TARGET_KG) * 100, 1), 100.0) if MONTHLY_TARGET_KG > 0 else 0.0

    return {
        "total_logs": summary["total_logs"],
        "recycled_kg": recycled_kg,
        "rejected_logs": summary["rejected_logs"],
        "total_co2_saved": round(summary["total_co2_saved"], 2),
        "target_kg": MONTHLY_TARGET_KG,
        "target_pct": target_pct,
        "dept_leaderboard": dept_leaderboard,
        "recent_logs": recent_logs
    }


def get_all_logs(department_filter="", verification_filter=""):
    """Fetches all waste logs with optional department and verification filters."""
    conn = get_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM waste_logs WHERE 1=1"
    params = []

    if department_filter:
        query += " AND department_code = ?"
        params.append(department_filter)

    if verification_filter:
        query += " AND verification_status = ?"
        params.append(verification_filter)

    query += " ORDER BY id DESC"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return rows


def delete_waste_log(log_id):
    """Deletes a single log entry by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM waste_logs WHERE id = ?", (log_id,))
    conn.commit()
    conn.close()


def clear_all_logs():
    """Clears all waste logs and pickup schedules for a fresh demo reset."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM waste_logs")
    cursor.execute("DELETE FROM pickup_schedules")
    conn.commit()
    conn.close()