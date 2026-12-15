import gui


def render_admin_page(
    admin_role="",
    departments=None,
    dept_filter="",
    verify_filter="",
    stats=None,
    bin_status=None,
    logs=None,
    pickups=None,
    error=None,
    notice=None,
):
    error_html = (
        f'<section class="error-banner" role="alert"><strong>Notice:</strong> {gui.esc(error)}</section>'
        if error
        else ""
    )
    notice_html = (
        f'<section class="notice-banner" role="status"><strong>Update:</strong> {gui.esc(notice)}</section>'
        if notice
        else ""
    )

    if not admin_role:
        body_content = f"""
        {error_html}
        <section class="form-card" style="max-width: 480px; margin: 20px auto; width: 100%;">
          <h2 class="form-title">Facility Management &amp; HR Portal</h2>
          <p style="font-size: 13.5px; color: var(--text-muted); margin-bottom: 18px;">
            Sign in with your operational PIN to verify pantry recyclables, cross-check department logs, and schedule <strong>MPSepang</strong> collections.
          </p>
          <form method="POST" action="/admin">
            <input type="hidden" name="action" value="login" />
            <div class="form-group" style="margin-bottom: 14px;">
              <label for="role_select">Select Role <span class="req">*</span></label>
              <select id="role_select" name="role" required>
                <option value="Facility Management">Facility Management (Physical Verification)</option>
                <option value="HR">Human Resources (Cross-Check &amp; MPSepang Scheduling)</option>
              </select>
            </div>
            <div class="form-group">
              <label for="admin_pin">Access PIN <span class="req">*</span></label>
              <input type="password" id="admin_pin" name="admin_pin" placeholder="Facility: 1234 | HR: 5678" required />
            </div>
            <button type="submit" class="submit-btn">Unlock Operations Console</button>
          </form>
        </section>
        """
    else:
        bin_status = bin_status or {}
        verified_kg = bin_status.get("verified_kg", 0.0)
        pending_kg = bin_status.get("pending_kg", 0.0)
        threshold_kg = bin_status.get("threshold_kg", 50.0)
        fill_pct = bin_status.get("fill_pct", 0.0)
        is_ready = bin_status.get("is_pickup_ready", False)
        cat_bd = bin_status.get("category_breakdown", {})

        ready_badge = (
            '<span class="status-pill pill-verified">PICKUP THRESHOLD REACHED — READY FOR MPSEPANG</span>'
            if is_ready
            else '<span class="status-pill pill-pending">ACCUMULATING STOCK</span>'
        )

        cat_cards = []
        cat_labels = {
            "PC": "Paper & Cardboard (MPSepang)",
            "P": "Plastics (MPSepang)",
            "MG": "Metal & Glass (MPSepang)",
            "OEW": "Office E-Waste (DOE Contractor)"
        }
        for code in ("PC", "P", "MG", "OEW"):
            info = cat_bd.get(code, {"verified_kg": 0.0, "pending_kg": 0.0})
            cat_cards.append(f"""
            <div class="summary-item">
              <span>{gui.esc(code)} — {gui.esc(cat_labels[code])}</span>
              <strong>{gui.esc(info['verified_kg'])} kg verified</strong>
              <span style="font-size:11.5px;">({gui.esc(info['pending_kg'])} kg pending check)</span>
            </div>
            """)

        bin_panel_html = f"""
        <section class="overview-card">
          <div class="section-header-row" style="margin-bottom: 4px;">
            <div>
              <h2 class="form-title-inline">Cyberjaya Pantry Bin Capacity &amp; Stock Verification</h2>
              <p class="privacy-note">Facility Management verifies physical items; HR cross-checks verified weight before booking MPSepang.</p>
            </div>
            {ready_badge}
          </div>

          <div class="summary-strip">
            {"".join(cat_cards)}
          </div>

          <div class="goal-box">
            <div class="goal-header">
              <span>Verified Uncollected Stock Ready for Pickup: <strong>{gui.esc(verified_kg)} kg</strong> / {gui.esc(threshold_kg)} kg threshold (Pending Facility Check: {gui.esc(pending_kg)} kg)</span>
              <strong>{gui.esc(fill_pct)}%</strong>
            </div>
            <div class="progress-track">
              <div class="progress-fill" style="width: {gui.esc(fill_pct)}%;"></div>
            </div>
          </div>
        </section>
        """

        # HR Pickup Scheduler Card (Visible to HR, or previewed as locked info for Facility Management)
        if admin_role == "HR":
            scheduler_html = f"""
            <section class="form-card">
              <div class="section-header-row">
                <div>
                  <h2 class="form-title-inline">HR Cross-Check &amp; MPSepang Collection Scheduler</h2>
                  <p class="privacy-note">Cross-check Facility Management's verified stock above, then schedule MPSepang (or DOE E-Waste collector) to dispatch a pickup manifest.</p>
                </div>
                <a href="/export" class="nav-pill">Download Full CSV Manifest</a>
              </div>

              <form method="POST" action="/admin">
                <input type="hidden" name="action" value="schedule_pickup" />
                <div class="form-grid" style="grid-template-columns: 1.3fr 1fr 1fr;">
                  <div class="form-group">
                    <label for="collector_name">Collection Partner <span class="req">*</span></label>
                    <select id="collector_name" name="collector_name" required>
                      <option value="MPSepang (Majlis Perbandaran Sepang)">MPSepang — Recyclables (PC, P, MG)</option>
                      <option value="DOE-Licensed E-Waste Collector">DOE-Licensed Contractor — Office E-Waste (OEW)</option>
                    </select>
                  </div>
                  <div class="form-group">
                    <label for="pickup_date">Pickup Date <span class="req">*</span></label>
                    <input type="date" id="pickup_date" name="pickup_date" required />
                  </div>
                  <div class="form-group">
                    <label for="pickup_slot">Time Slot <span class="req">*</span></label>
                    <select id="pickup_slot" name="pickup_slot" required>
                      <option value="Morning (09:00 AM - 12:00 PM)">Morning (09:00 AM - 12:00 PM)</option>
                      <option value="Afternoon (02:00 PM - 05:00 PM)">Afternoon (02:00 PM - 05:00 PM)</option>
                    </select>
                  </div>
                </div>
                <button type="submit" class="submit-btn">Confirm Cross-Check &amp; Schedule Pickup</button>
              </form>
            </section>
            """
        else:
            scheduler_html = """
            <section class="form-card">
              <div class="section-header-row" style="margin-bottom:0; border-bottom:none; padding-bottom:0;">
                <div>
                  <h2 class="form-title-inline">HR Cross-Check &amp; MPSepang Scheduling</h2>
                  <p class="privacy-note">You are signed in as <strong>Facility Management</strong>. Verify physical items below; switch to the <strong>HR</strong> role (PIN: 5678) to cross-check and schedule MPSepang collection.</p>
                </div>
                <a href="/export" class="nav-pill">Export CSV Report</a>
              </div>
            </section>
            """

        # Pickup Schedule History Table
        pickup_rows = []
        for p in (pickups or []):
            p_status = p["status"]
            complete_btn = (
                f"""
                <form method="POST" action="/admin" style="margin:0;">
                  <input type="hidden" name="action" value="complete_pickup" />
                  <input type="hidden" name="pickup_id" value="{gui.esc(p['id'])}" />
                  <button type="submit" class="nav-pill" style="padding:4px 10px; font-size:11.5px;">Mark Collected</button>
                </form>
                """
                if p_status == "Scheduled"
                else '<span class="status-pill pill-verified">Completed</span>'
            )
            pickup_rows.append(f"""
            <tr>
              <td>#PK-{gui.esc(p['id'])}</td>
              <td><strong>{gui.esc(p['collector_name'])}</strong></td>
              <td>{gui.esc(p['pickup_date'])} ({gui.esc(p['pickup_slot'])})</td>
              <td>{gui.esc(p['total_weight_kg'])} kg</td>
              <td>{gui.esc(p['category_summary'])}</td>
              <td>{gui.esc(p['scheduled_by'])}</td>
              <td>{complete_btn}</td>
            </tr>
            """)

        pickup_history_html = (
            f"""
            <section class="form-card">
              <h2 class="form-title">MPSepang &amp; Contractor Pickup Schedule</h2>
              <div class="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Manifest</th>
                      <th>Collector</th>
                      <th>Scheduled Date &amp; Slot</th>
                      <th>Weight</th>
                      <th>Breakdown</th>
                      <th>Approved By</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {"".join(pickup_rows)}
                  </tbody>
                </table>
              </div>
            </section>
            """
            if pickup_rows
            else ""
        )

        # Waste Logs Audit & Verification Table
        dept_options = gui.render_options(departments, dept_filter, "All Departments")
        verify_options = gui.render_options(
            ["Pending Verification", "Verified"],
            verify_filter,
            "All Verification States"
        )

        log_rows = []
        for row in (logs or []):
            v_status = row["verification_status"]
            c_status = row["collection_status"]
            v_pill = "pill-verified" if v_status == "Verified" else "pill-pending"
            c_pill = "pill-collected" if c_status == "Collected" else "pill-pending"

            verify_action = (
                f"""
                <form method="POST" action="/admin" style="display:inline;">
                  <input type="hidden" name="action" value="verify_one" />
                  <input type="hidden" name="log_id" value="{gui.esc(row['id'])}" />
                  <button type="submit" class="nav-pill" style="padding:4px 10px; font-size:11.5px; border-color:var(--brand-primary); color:var(--brand-primary);">Verify</button>
                </form>
                """
                if v_status == "Pending Verification" and row["classification_status"] != "Not Recyclable"
                else ""
            )

            log_rows.append(f"""
            <tr>
              <td>#{gui.esc(row['id'])}</td>
              <td>{gui.esc(row['employee_name'])}</td>
              <td>{gui.esc(row['department_code'])}</td>
              <td>{gui.esc(row['category_code'])}</td>
              <td>{gui.esc(row['weight_kg'])} kg</td>
              <td>{gui.esc(row['classification_status'])}</td>
              <td><span class="status-pill {v_pill}">{gui.esc(v_status)}</span></td>
              <td><span class="status-pill {c_pill}">{gui.esc(c_status)}</span></td>
              <td style="white-space:nowrap;">
                {verify_action}
                <form method="POST" action="/admin" style="display:inline;">
                  <input type="hidden" name="action" value="delete" />
                  <input type="hidden" name="log_id" value="{gui.esc(row['id'])}" />
                  <button type="submit" class="nav-pill" style="padding:4px 10px; font-size:11.5px; color:#DC2626; border-color:#FCA5A5;">Delete</button>
                </form>
              </td>
            </tr>
            """)

        logs_table_html = (
            f"""
            <div class="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Employee</th>
                    <th>Dept</th>
                    <th>Cat</th>
                    <th>Weight</th>
                    <th>Result</th>
                    <th>Verification</th>
                    <th>Collection</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {"".join(log_rows)}
                </tbody>
              </table>
            </div>
            """
            if log_rows
            else '<p style="font-size: 14px; color: var(--text-muted);">No waste logs match the selected filter.</p>'
        )

        body_content = f"""
        {error_html}
        {notice_html}
        {bin_panel_html}
        {scheduler_html}
        {pickup_history_html}

        <section class="form-card">
          <div class="section-header-row">
            <div>
              <h2 class="form-title-inline">Employee Waste Logs &amp; Verification Queue</h2>
              <p class="privacy-note">Facility Management inspects physical pantry bins and verifies each recyclable entry before HR cross-checks.</p>
            </div>
            <div class="nav-actions">
              <form method="POST" action="/admin" style="margin:0;">
                <input type="hidden" name="action" value="verify_all" />
                <button type="submit" class="nav-pill" style="border-color:var(--brand-primary); color:var(--brand-primary);">Verify All Pending</button>
              </form>
              <form method="POST" action="/admin" style="margin:0;" onsubmit="return confirm('Clear ALL waste logs and pickup schedules for a fresh demo?');">
                <input type="hidden" name="action" value="clear_all" />
                <button type="submit" class="nav-pill" style="color:#DC2626; border-color:#FCA5A5;">Reset Demo Data</button>
              </form>
            </div>
          </div>

          <form method="GET" action="/admin" style="display:flex; gap:10px; margin-bottom:18px; align-items:center; flex-wrap:wrap;">
            <select name="dept" style="max-width: 240px;">
              {dept_options}
            </select>
            <select name="vstatus" style="max-width: 240px;">
              {verify_options}
            </select>
            <button type="submit" class="nav-pill" style="height:48px; padding:0 18px;">Apply Filter</button>
          </form>

          {logs_table_html}
        </section>
        """

    role_badge = f"Role: {gui.esc(admin_role)}" if admin_role else "Operations Login"
    logout_btn = (
        """
        <form method="POST" action="/admin" style="margin:0;">
          <input type="hidden" name="action" value="logout" />
          <button type="submit" class="nav-pill">Switch Role / Lock</button>
        </form>
        """
        if admin_role
        else ""
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>GreenLedger — Facility &amp; HR Operations Portal</title>
  {gui.base_styles()}
</head>
<body>
  <header class="navbar">
    <div class="navbar-inner">
      <div class="brand-group">
        <div class="brand-icon">♻</div>
        <div>
          <div class="brand-title-row">
            <h1 class="brand-title">GreenLedger</h1>
            <span class="version-badge">{role_badge}</span>
          </div>
          <p class="brand-subtitle">Cyberjaya Facility Verification &amp; HR MPSepang Dispatch</p>
        </div>
      </div>
      <div class="nav-actions">
        <a href="/" class="nav-pill">Pantry Kiosk View</a>
        {logout_btn}
        <button type="button" id="themeToggle" class="theme-toggle" onclick="toggleTheme()">
          Dark Mode
        </button>
      </div>
    </div>
  </header>

  <main class="container">
    {body_content}
  </main>

  {gui.theme_script()}
</body>
</html>
"""