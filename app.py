import csv
import io
from flask import Flask, request, Response, session, redirect, url_for
import database
import classifier
import gui
import admin_gui

app = Flask(__name__)
app.secret_key = "greenledger-cyberjaya-secret-key"

ROLE_PINS = {
    "Facility Management": "1234",
    "HR": "5678"
}

# Initialize SQLite database on startup
database.init_db()


def _get_safety_note(category_code, waste_condition):
    """Returns a Workplace Health & Safety callout (ESG Social Pillar) for hazardous items."""
    if category_code == "OEW":
        return "Workplace Safety (ESG Social): Do not crush, puncture, or discard lithium batteries/electronics in regular bins to prevent fire hazards."
    if waste_condition == "Greasy / Wet / Broken":
        return "Workplace Safety (ESG Social): Handle broken glass or sharp edges with care; keep contaminated waste sealed in General Waste."
    return ""


@app.route("/", methods=["GET", "POST"])
def index():
    error = None
    result = None
    form_data = {}

    if request.method == "POST":
        employee_name = request.form.get("employee_name", "").strip()
        department_code = request.form.get("department_code", "").strip()
        category_code = request.form.get("category_code", "").strip()
        weight_raw = request.form.get("weight_kg", "").strip()
        waste_condition = request.form.get("waste_condition", "").strip()

        form_data = {
            "employee_name": employee_name,
            "department_code": department_code,
            "category_code": category_code,
            "weight_kg": weight_raw,
            "waste_condition": waste_condition
        }

        is_valid, error_msg, weight_kg = classifier.validate_input(
            employee_name, department_code, category_code, weight_raw, waste_condition
        )

        if not is_valid:
            error = error_msg
        else:
            status, badge_color, instruction = classifier.classify_waste(
                category_code, waste_condition
            )

            timestamp, co2_saved = database.save_waste_log(
                employee_name=employee_name,
                department_code=department_code,
                category_code=category_code,
                weight_kg=weight_kg,
                waste_condition=waste_condition,
                classification_status=status,
                disposal_instruction=instruction
            )

            result = {
                "name": employee_name,
                "dept": department_code,
                "weight": weight_kg,
                "status": status,
                "color": badge_color,
                "instruction": instruction,
                "safety_note": _get_safety_note(category_code, waste_condition),
                "co2_saved": co2_saved,
                "timestamp": timestamp
            }
            form_data = {}

    stats = database.get_company_stats()

    return gui.render_ecograb_page(
        departments=classifier.VALID_DEPARTMENTS,
        categories=classifier.VALID_CATEGORIES,
        conditions=classifier.VALID_CONDITIONS,
        stats=stats,
        error=error,
        result=result,
        form_data=form_data
    )


@app.route("/admin", methods=["GET", "POST"])
def admin_panel():
    error = None
    notice = None
    admin_role = session.get("admin_role", "")

    if request.method == "POST":
        action = request.form.get("action", "")

        if action == "login":
            selected_role = request.form.get("role", "").strip()
            pin = request.form.get("admin_pin", "").strip()
            if selected_role in ROLE_PINS and pin == ROLE_PINS[selected_role]:
                session["admin_role"] = selected_role
                admin_role = selected_role
            else:
                error = "Invalid PIN for the selected role. Demo PINs — Facility Management: 1234 | HR: 5678"

        elif action == "logout":
            session.pop("admin_role", None)
            return redirect(url_for("admin_panel"))

        elif admin_role:
            if action == "verify_one":
                log_id = request.form.get("log_id", "")
                if log_id.isdigit():
                    database.verify_waste_log(int(log_id), verifier_role=admin_role)
                    notice = f"Log #{log_id} verified by {admin_role} and added to ready-for-pickup stock."

            elif action == "verify_all":
                count = database.verify_all_pending(verifier_role=admin_role)
                notice = f"{count} pending waste log(s) verified by {admin_role}."

            elif action == "schedule_pickup":
                if admin_role != "HR":
                    error = "Only HR can cross-check and schedule MPSepang pickups."
                else:
                    collector = request.form.get("collector_name", "").strip()
                    p_date = request.form.get("pickup_date", "").strip()
                    p_slot = request.form.get("pickup_slot", "").strip()
                    if not collector or not p_date or not p_slot:
                        error = "Please select a collection partner, date, and time slot."
                    else:
                        ok, msg = database.schedule_pickup(collector, p_date, p_slot, scheduled_by="HR")
                        if ok:
                            notice = msg
                        else:
                            error = msg

            elif action == "complete_pickup":
                pickup_id = request.form.get("pickup_id", "")
                if pickup_id.isdigit():
                    database.complete_pickup(int(pickup_id))
                    notice = f"Pickup manifest #PK-{pickup_id} marked as Completed."

            elif action == "delete":
                log_id = request.form.get("log_id", "")
                if log_id.isdigit():
                    database.delete_waste_log(int(log_id))
                    notice = f"Deleted log entry #{log_id}."

            elif action == "clear_all":
                database.clear_all_logs()
                notice = "All waste logs and pickup schedules cleared for a fresh demo."

    dept_filter = request.args.get("dept", "").strip()
    verify_filter = request.args.get("vstatus", "").strip()

    stats = database.get_company_stats()
    bin_status = database.get_bin_capacity_status() if admin_role else {}
    all_logs = database.get_all_logs(dept_filter, verify_filter) if admin_role else []
    pickups = database.get_pickup_schedules() if admin_role else []

    return admin_gui.render_admin_page(
        admin_role=admin_role,
        departments=classifier.VALID_DEPARTMENTS,
        dept_filter=dept_filter,
        verify_filter=verify_filter,
        stats=stats,
        bin_status=bin_status,
        logs=all_logs,
        pickups=pickups,
        error=error,
        notice=notice
    )


@app.route("/export")
def export_csv():
    """Exports all waste logs and verification/collection status as a downloadable CSV report."""
    logs = database.get_all_logs()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Log ID",
        "Employee Name",
        "Department Code",
        "Category Code",
        "Weight (kg)",
        "Waste Condition",
        "Classification Status",
        "Verification Status",
        "Verified By",
        "Collection Status",
        "CO2 Saved (kg)",
        "Logged At"
    ])

    for row in logs:
        writer.writerow([
            row["id"],
            row["employee_name"],
            row["department_code"],
            row["category_code"],
            row["weight_kg"],
            row["waste_condition"],
            row["classification_status"],
            row["verification_status"],
            row["verified_by"] or "",
            row["collection_status"],
            row["co2_saved_kg"],
            row["logged_at"]
        ])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=greenledger_cyberjaya_manifest.csv"}
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)