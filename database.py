"""
database.py — GreenLedger V3.0 SQLite Persistence, Rate-Limiting & Bag Reconciliation
"""

import sqlite3
from datetime import datetime, timedelta
from classifier import VALID_DEPARTMENTS, BIN_INFO

DB_PATH = "greenledger.db"
BIN_CAPACITY_KG = 25.0
MONTHLY_GOAL_KG = 100.0
MAX_TAPS_PER_MINUTE = 6


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS waste_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            department_code TEXT NOT NULL,
            item_id TEXT NOT NULL,
            item_label TEXT NOT NULL,
            category_code TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            est_weight_kg REAL NOT NULL,
            co2_saved_kg REAL NOT NULL,
            accepted INTEGER NOT NULL,
            flagged INTEGER NOT NULL DEFAULT 0,
            verification_status TEXT NOT NULL DEFAULT 'Pending',
            collection_status TEXT NOT NULL DEFAULT 'In Bin',
            verified_at TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS bag_reconciliations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cleared_at TEXT NOT NULL,
            est_logged_kg REAL NOT NULL,
            actual_bag_kg REAL NOT NULL,
            accuracy_pct REAL NOT NULL,
            notes TEXT
        )
    """)

    conn.commit()
    conn.close()


def check_rate_limit():
    """Prevents kiosk button-spamming (max 6 submissions per minute)."""
    conn = get_conn()
    cutoff = (datetime.now() - timedelta(minutes=1)).strftime("%Y-%m-%d %H:%M:%S")
    row = conn.execute(
        "SELECT COUNT(*) AS cnt FROM waste_logs WHERE timestamp >= ?", (cutoff,)
    ).fetchone()
    conn.close()
    if row["cnt"] >= MAX_TAPS_PER_MINUTE:
        raise ValueError(
            "Kiosk cooldown active (max 6 logs/minute) to prevent duplicate taps. Please wait a few seconds."
        )


def insert_drop(result: dict) -> int:
    conn = get_conn()
    cur = conn.cursor()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    v_status = (
        "Blocked"
        if not result["accepted"]
        else ("Flagged" if result["flagged"] else "Pending")
    )
    c_status = "N/A" if not result["accepted"] else "In Bin"

    cur.execute(
        """
        INSERT INTO waste_logs (
            timestamp, department_code, item_id, item_label, category_code,
            quantity, est_weight_kg, co2_saved_kg, accepted, flagged,
            verification_status, collection_status
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            now_str,
            result["department_code"],
            result["item_id"],
            result["item_label"],
            result["category_code"],
            result["quantity"],
            result["est_weight_kg"],
            result["co2_saved_kg"],
            1 if result["accepted"] else 0,
            1 if result["flagged"] else 0,
            v_status,
            c_status,
        ),
    )
    log_id = cur.lastrowid
    conn.commit()
    conn.close()
    return log_id


def get_dashboard_stats() -> dict:
    conn = get_conn()

    totals = conn.execute("""
        SELECT
            COALESCE(SUM(CASE WHEN accepted = 1 THEN est_weight_kg ELSE 0 END), 0) AS total_diverted_kg,
            COALESCE(SUM(CASE WHEN accepted = 1 THEN co2_saved_kg ELSE 0 END), 0) AS total_co2_kg,
            COALESCE(SUM(CASE WHEN accepted = 0 THEN 1 ELSE 0 END), 0) AS contamination_blocked,
            COALESCE(SUM(CASE WHEN accepted = 1 AND collection_status = 'In Bin' THEN est_weight_kg ELSE 0 END), 0) AS current_bin_kg,
            COALESCE(SUM(CASE WHEN accepted = 1 AND verification_status IN ('Pending', 'Flagged') THEN 1 ELSE 0 END), 0) AS pending_count
        FROM waste_logs
    """).fetchone()

    last_verified_row = conn.execute("""
        SELECT verified_at FROM waste_logs
        WHERE verified_at IS NOT NULL
        ORDER BY verified_at DESC LIMIT 1
    """).fetchone()

    latest_audit = conn.execute("""
        SELECT * FROM bag_reconciliations ORDER BY id DESC LIMIT 1
    """).fetchone()

    audit_history = conn.execute("""
        SELECT * FROM bag_reconciliations ORDER BY id DESC LIMIT 5
    """).fetchall()

    dept_rows = conn.execute("""
        SELECT department_code,
               COUNT(*) AS drop_count,
               ROUND(SUM(est_weight_kg), 2) AS dept_kg
        FROM waste_logs
        WHERE accepted = 1
        GROUP BY department_code
        ORDER BY dept_kg DESC
    """).fetchall()

    cat_rows = conn.execute("""
        SELECT category_code,
               ROUND(SUM(est_weight_kg), 2) AS cat_kg
        FROM waste_logs
        WHERE accepted = 1 AND collection_status = 'In Bin'
        GROUP BY category_code
    """).fetchall()

    recent_logs = conn.execute("""
        SELECT * FROM waste_logs ORDER BY id DESC LIMIT 15
    """).fetchall()

    conn.close()

    current_bin_kg = round(totals["current_bin_kg"], 2)
    bin_pct = min(round((current_bin_kg / BIN_CAPACITY_KG) * 100, 1), 100.0)
    total_diverted = round(totals["total_diverted_kg"], 2)
    goal_pct = min(round((total_diverted / MONTHLY_GOAL_KG) * 100, 1), 100.0)

    leaderboard = []
    for code, name in VALID_DEPARTMENTS.items():
        match = next((r for r in dept_rows if r["department_code"] == code), None)
        leaderboard.append({
            "code": code,
            "name": name,
            "drops": match["drop_count"] if match else 0,
            "kg": match["dept_kg"] if match else 0.0,
        })
    leaderboard.sort(key=lambda x: x["kg"], reverse=True)

    category_breakdown = []
    for code, meta in BIN_INFO.items():
        match = next((r for r in cat_rows if r["category_code"] == code), None)
        category_breakdown.append({
            "code": code,
            "name": meta["name"],
            "bin": meta["bin"],
            "color": meta["color"],
            "kg": match["cat_kg"] if match else 0.0,
        })

    return {
        "total_diverted_kg": total_diverted,
        "total_co2_kg": round(totals["total_co2_kg"], 2),
        "contamination_blocked": totals["contamination_blocked"],
        "current_bin_kg": current_bin_kg,
        "bin_capacity_kg": BIN_CAPACITY_KG,
        "bin_pct": bin_pct,
        "monthly_goal_kg": MONTHLY_GOAL_KG,
        "goal_pct": goal_pct,
        "pending_count": totals["pending_count"],
        "last_verified": (
            last_verified_row["verified_at"]
            if last_verified_row
            else "Awaiting First Check"
        ),
        "latest_audit": dict(latest_audit) if latest_audit else None,
        "audit_history": [dict(r) for r in audit_history],
        "leaderboard": leaderboard,
        "category_breakdown": category_breakdown,
        "recent_logs": [dict(r) for r in recent_logs],
    }


def verify_all_pending():
    conn = get_conn()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    conn.execute(
        """
        UPDATE waste_logs
        SET verification_status = 'Verified', verified_at = ?
        WHERE accepted = 1 AND verification_status IN ('Pending', 'Flagged')
        """,
        (now_str,),
    )
    conn.commit()
    conn.close()


def delete_log(log_id: int):
    conn = get_conn()
    conn.execute("DELETE FROM waste_logs WHERE id = ?", (log_id,))
    conn.commit()
    conn.close()


def reconcile_and_clear_bins(actual_bag_kg: float, notes: str = ""):
    """Compares kiosk estimated weight against actual weighed bag and clears current bin stock."""
    if actual_bag_kg <= 0:
        raise ValueError("Actual cleared bag weight must be greater than 0 kg.")

    conn = get_conn()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

    # Auto-verify any remaining items in the bin upon physical clearance
    conn.execute(
        """
        UPDATE waste_logs
        SET verification_status = 'Verified', verified_at = COALESCE(verified_at, ?)
        WHERE accepted = 1 AND collection_status = 'In Bin'
        """,
        (now_str,),
    )

    est_row = conn.execute("""
        SELECT COALESCE(SUM(est_weight_kg), 0) AS est_kg
        FROM waste_logs
        WHERE accepted = 1 AND collection_status = 'In Bin'
    """).fetchone()

    est_kg = round(est_row["est_kg"], 2)
    if est_kg <= 0:
        conn.close()
        raise ValueError("No uncollected items currently in the bins to reconcile.")

    diff = abs(est_kg - actual_bag_kg)
    accuracy = max(round((1 - (diff / max(est_kg, actual_bag_kg))) * 100, 1), 0.0)

    conn.execute(
        """
        INSERT INTO bag_reconciliations (cleared_at, est_logged_kg, actual_bag_kg, accuracy_pct, notes)
        VALUES (?, ?, ?, ?, ?)
        """,
        (now_str, est_kg, round(actual_bag_kg, 2), accuracy, notes.strip()),
    )

    conn.execute("""
        UPDATE waste_logs
        SET collection_status = 'Cleared'
        WHERE accepted = 1 AND collection_status = 'In Bin'
    """)

    conn.commit()
    conn.close()


def get_all_logs_for_export():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM waste_logs ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def seed_demo_data():
    """Populates realistic office sample data if database is empty."""
    conn = get_conn()
    count = conn.execute("SELECT COUNT(*) AS c FROM waste_logs").fetchone()["c"]
    if count > 0:
        conn.close()
        return

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    verified_time = (datetime.now() - timedelta(hours=1)).strftime("%Y-%m-%d %H:%M")

    samples = [
        (now, "IT", "paper_stack", "A4 Paper Stack / Notes", "PC", 4, 1.00, 0.90, 1, 0, "Verified", "In Bin", verified_time),
        (now, "ENG", "cardboard_box", "Cardboard / Parcel Box", "PC", 3, 1.50, 1.35, 1, 0, "Verified", "In Bin", verified_time),
        (now, "HR", "plastic_bottle", "Plastic Bottle / Drink Cup", "P", 6, 0.18, 0.27, 1, 0, "Verified", "In Bin", verified_time),
        (now, "MKT", "food_container", "Takeaway Food Container", "P", 1, 0.00, 0.00, 0, 0, "Blocked", "N/A", None),
        (now, "FIN", "aluminium_can", "Aluminium Drink Can", "MG", 5, 0.10, 0.21, 1, 0, "Pending", "In Bin", None),
        (now, "OPS", "batteries_cables", "Dead Batteries / Cables", "OEW", 2, 0.20, 0.64, 1, 0, "Pending", "In Bin", None),
    ]
    conn.executemany(
        """
        INSERT INTO waste_logs (
            timestamp, department_code, item_id, item_label, category_code,
            quantity, est_weight_kg, co2_saved_kg, accepted, flagged,
            verification_status, collection_status, verified_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        samples,
    )

    conn.execute(
        """
        INSERT INTO bag_reconciliations (cleared_at, est_logged_kg, actual_bag_kg, accuracy_pct, notes)
        VALUES (?, 18.4, 17.9, 97.3, 'Weekly pantry bag check — clean separation')
        """,
        (verified_time,),
    )

    conn.commit()
    conn.close()