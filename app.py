"""
app.py — GreenLedger V3.0 Main Flask Controller
"""

import csv
import io
from flask import Flask, request, session, redirect, url_for, Response
from classifier import evaluate_drop
from database import (
    init_db,
    seed_demo_data,
    check_rate_limit,
    insert_drop,
    get_dashboard_stats,
    verify_all_pending,
    delete_log,
    reconcile_and_clear_bins,
    get_all_logs_for_export,
)
from gui import render_kiosk
from admin_gui import render_admin

app = Flask(__name__)
app.secret_key = "greenledger-v3-office-kiosk-secret"
ADMIN_PIN = "1234"

init_db()
seed_demo_data()


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None

    if request.method == "POST":
        try:
            check_rate_limit()
            item_id = request.form.get("item_id", "").strip()
            dept_code = request.form.get("department_code", "").strip()
            qty = int(request.form.get("quantity", "1"))
            is_clean = request.form.get("is_clean", "yes") == "yes"

            result = evaluate_drop(item_id, dept_code, qty, is_clean)
            insert_drop(result)
        except ValueError as exc:
            error = str(exc)

    stats = get_dashboard_stats()
    return render_kiosk(stats=stats, result=result, error=error)


@app.route("/admin", methods=["GET", "POST"])
def admin_panel():
    error = None
    if request.method == "POST":
        pin = request.form.get("pin", "").strip()
        if pin == ADMIN_PIN:
            session["admin_auth"] = True
        else:
            error = "Invalid Admin PIN."

    authenticated = session.get("admin_auth", False)
    stats = get_dashboard_stats()
    return render_admin(authenticated=authenticated, stats=stats, error=error)


@app.route("/admin/verify", methods=["POST"])
def admin_verify():
    if not session.get("admin_auth"):
        return redirect(url_for("admin_panel"))
    verify_all_pending()
    stats = get_dashboard_stats()
    return render_admin(
        authenticated=True,
        stats=stats,
        message="Physical bin check recorded. Public kiosk trust timestamp updated.",
    )


@app.route("/admin/reconcile", methods=["POST"])
def admin_reconcile():
    if not session.get("admin_auth"):
        return redirect(url_for("admin_panel"))
    try:
        actual_kg = float(request.form.get("actual_bag_kg", "0"))
        notes = request.form.get("notes", "")
        reconcile_and_clear_bins(actual_kg, notes)
        stats = get_dashboard_stats()
        return render_admin(
            authenticated=True,
            stats=stats,
            message="Bag weight reconciled and bin counter reset to 0.0 kg.",
        )
    except ValueError as exc:
        stats = get_dashboard_stats()
        return render_admin(authenticated=True, stats=stats, error=str(exc))


@app.route("/admin/delete/<int:log_id>", methods=["POST"])
def admin_delete(log_id):
    if not session.get("admin_auth"):
        return redirect(url_for("admin_panel"))
    delete_log(log_id)
    stats = get_dashboard_stats()
    return render_admin(authenticated=True, stats=stats, message=f"Removed log #{log_id}.")


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_auth", None)
    return redirect(url_for("admin_panel"))


@app.route("/export")
def export_csv():
    if not session.get("admin_auth"):
        return redirect(url_for("admin_panel"))

    rows = get_all_logs_for_export()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Log ID", "Timestamp", "Department", "Item", "Category",
        "Quantity", "Estimated Weight (kg)", "CO2 Saved (kg)",
        "Accepted", "Audit Status", "Bin State"
    ])
    for r in rows:
        writer.writerow([
            r["id"], r["timestamp"], r["department_code"], r["item_label"],
            r["category_code"], r["quantity"], r["est_weight_kg"], r["co2_saved_kg"],
            "Yes" if r["accepted"] else "Blocked", r["verification_status"], r["collection_status"]
        ])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=greenledger_esg_report.csv"},
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)