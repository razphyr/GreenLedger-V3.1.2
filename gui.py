import html


def esc(value):
    """Safely escape text before inserting into HTML."""
    if value is None:
        return ""
    return html.escape(str(value))


def mask_name(name):
    """Masks employee names on the public pantry kiosk for ESG data privacy."""
    cleaned = str(name or "").strip()
    if len(cleaned) <= 2:
        return cleaned[0] + "*" if cleaned else "Anonymous"
    return cleaned[:2] + "*" * (len(cleaned) - 2)


def render_options(items, selected_value="", placeholder="-- Select --"):
    """Build <option> tags from a dict, list/tuple of values, or (code, label) pairs."""
    options_html = [f'<option value="">{esc(placeholder)}</option>']
    if not items:
        return "\n".join(options_html)

    iterable = items.items() if isinstance(items, dict) else items

    for item in iterable:
        if isinstance(item, (list, tuple)) and len(item) >= 2:
            val, label = str(item[0]), f"{item[0]} — {item[1]}"
        else:
            val, label = str(item), str(item)

        selected_attr = " selected" if val == str(selected_value) else ""
        options_html.append(
            f'<option value="{esc(val)}"{selected_attr}>{esc(label)}</option>'
        )
    return "\n".join(options_html)


def base_styles():
    return """
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    :root {
      --bg-canvas: #F5F8F6;
      --bg-surface: #FFFFFF;
      --bg-subtle: #F8FAFC;
      --border-subtle: #E2E8F0;
      --brand-primary: #15803D;
      --brand-hover: #166534;
      --brand-tint: #DCFCE7;
      --accent-teal: #0D9488;
      --text-main: #0F172A;
      --text-muted: #475569;
      --text-subtle: #94A3B8;
      --card-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
    }

    body.dark-theme {
      --bg-canvas: #0B1120;
      --bg-surface: #1E293B;
      --bg-subtle: #0F172A;
      --border-subtle: #334155;
      --brand-primary: #22C55E;
      --brand-hover: #16A34A;
      --brand-tint: rgba(34, 197, 94, 0.16);
      --accent-teal: #2DD4BF;
      --text-main: #F8FAFC;
      --text-muted: #CBD5E1;
      --text-subtle: #64748B;
      --card-shadow: 0 4px 18px rgba(0, 0, 0, 0.35);
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    body {
      background-color: var(--bg-canvas);
      color: var(--text-main);
      min-height: 100vh;
      line-height: 1.5;
      transition: background-color 0.2s ease, color 0.2s ease;
    }

    .navbar {
      background-color: var(--bg-surface);
      border-bottom: 1px solid var(--border-subtle);
      padding: 16px 24px;
    }

    .navbar-inner {
      max-width: 920px;
      margin: 0 auto;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
    }

    .brand-group {
      display: flex;
      align-items: center;
      gap: 14px;
    }

    .brand-icon {
      width: 44px;
      height: 44px;
      background-color: var(--brand-tint);
      color: var(--brand-primary);
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 22px;
      font-weight: 700;
      flex-shrink: 0;
    }

    .brand-title-row {
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .brand-title {
      font-size: 20px;
      font-weight: 700;
      color: var(--text-main);
      letter-spacing: -0.02em;
    }

    .version-badge {
      background-color: var(--brand-tint);
      color: var(--brand-primary);
      font-size: 11px;
      font-weight: 700;
      padding: 2px 9px;
      border-radius: 999px;
    }

    .brand-subtitle {
      font-size: 13px;
      color: var(--text-muted);
    }

    .nav-actions {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }

    .nav-pill, .theme-toggle {
      font-size: 12.5px;
      font-weight: 600;
      color: var(--text-main);
      background-color: var(--bg-subtle);
      border: 1px solid var(--border-subtle);
      padding: 8px 14px;
      border-radius: 999px;
      cursor: pointer;
      text-decoration: none;
      white-space: nowrap;
      transition: border-color 0.15s ease, background-color 0.15s ease;
    }

    .nav-pill:hover, .theme-toggle:hover {
      border-color: var(--brand-primary);
    }

    .container {
      max-width: 920px;
      margin: 26px auto 48px;
      padding: 0 20px;
      display: flex;
      flex-direction: column;
      gap: 20px;
    }

    .overview-card, .form-card {
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: 16px;
      padding: 22px 24px;
      box-shadow: var(--card-shadow);
    }

    .overview-card {
      display: flex;
      flex-direction: column;
      gap: 16px;
    }

    .summary-strip {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 12px;
    }

    .summary-item {
      background: var(--bg-subtle);
      border: 1px solid var(--border-subtle);
      border-radius: 12px;
      padding: 12px 14px;
      font-size: 12px;
      color: var(--text-muted);
    }

    .summary-item strong {
      display: block;
      font-size: 17px;
      color: var(--text-main);
      margin-top: 2px;
    }

    .co2-value { color: var(--accent-teal) !important; }
    .rejected-value { color: #DC2626 !important; }
    body.dark-theme .rejected-value { color: #F87171 !important; }

    .goal-box {
      display: flex;
      flex-direction: column;
      gap: 6px;
    }

    .goal-header {
      display: flex;
      justify-content: space-between;
      font-size: 12.5px;
      color: var(--text-muted);
    }

    .goal-header strong { color: var(--brand-primary); }

    .progress-track {
      width: 100%;
      height: 10px;
      background-color: var(--bg-subtle);
      border: 1px solid var(--border-subtle);
      border-radius: 999px;
      overflow: hidden;
    }

    .progress-fill {
      height: 100%;
      background-color: var(--brand-primary);
      border-radius: 999px;
      transition: width 0.3s ease;
    }

    .bin-guide {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 10px;
      margin-bottom: 20px;
    }

    .bin-pill {
      background-color: var(--bg-subtle);
      border: 1px solid var(--border-subtle);
      border-radius: 10px;
      padding: 10px 12px;
      font-size: 12px;
      color: var(--text-muted);
    }

    .bin-pill strong {
      display: block;
      font-size: 13px;
      color: var(--text-main);
    }

    .bin-blue   { border-left: 4px solid #2563EB; }
    .bin-orange { border-left: 4px solid #EA580C; }
    .bin-brown  { border-left: 4px solid #92400E; }
    .bin-purple { border-left: 4px solid #7C3AED; }

    .error-banner {
      background-color: #FEF2F2;
      border: 1px solid #FECACA;
      border-left: 5px solid #DC2626;
      color: #991B1B;
      border-radius: 12px;
      padding: 14px 18px;
      font-size: 14px;
    }

    body.dark-theme .error-banner {
      background-color: rgba(239, 68, 68, 0.14);
      border-color: rgba(239, 68, 68, 0.4);
      color: #FCA5A5;
    }

    .notice-banner {
      background-color: #F0FDF4;
      border: 1px solid #86EFAC;
      border-left: 5px solid #15803D;
      color: #166534;
      border-radius: 12px;
      padding: 14px 18px;
      font-size: 14px;
    }

    body.dark-theme .notice-banner {
      background-color: rgba(34, 197, 94, 0.14);
      border-color: rgba(34, 197, 94, 0.4);
      color: #86EFAC;
    }

    .result-card {
      border-radius: 16px;
      padding: 22px 24px;
      box-shadow: var(--card-shadow);
    }

    .result-success { background-color: #F0FDF4; border: 1px solid #86EFAC; border-left: 5px solid #15803D; color: #0F172A; }
    .result-success .result-status { color: #15803D; }
    .result-warning { background-color: #FFFBEB; border: 1px solid #FDE68A; border-left: 5px solid #D97706; color: #0F172A; }
    .result-warning .result-status { color: #B45309; }
    .result-danger  { background-color: #FEF2F2; border: 1px solid #FECACA; border-left: 5px solid #DC2626; color: #0F172A; }
    .result-danger .result-status  { color: #B91C1C; }
    .result-info    { background-color: #EFF6FF; border: 1px solid #BFDBFE; border-left: 5px solid #2563EB; color: #0F172A; }
    .result-info .result-status    { color: #1D4ED8; }

    body.dark-theme .result-success { background-color: rgba(34, 197, 94, 0.14); border-color: rgba(34, 197, 94, 0.4); color: #F8FAFC; }
    body.dark-theme .result-success .result-status { color: #4ADE80; }
    body.dark-theme .result-warning { background-color: rgba(245, 158, 11, 0.14); border-color: rgba(245, 158, 11, 0.4); color: #F8FAFC; }
    body.dark-theme .result-warning .result-status { color: #FBBF24; }
    body.dark-theme .result-danger  { background-color: rgba(239, 68, 68, 0.14); border-color: rgba(239, 68, 68, 0.4); color: #F8FAFC; }
    body.dark-theme .result-danger .result-status  { color: #F87171; }
    body.dark-theme .result-info    { background-color: rgba(59, 130, 246, 0.14); border-color: rgba(59, 130, 246, 0.4); color: #F8FAFC; }
    body.dark-theme .result-info .result-status    { color: #60A5FA; }

    .result-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 8px;
      flex-wrap: wrap;
      gap: 8px;
    }

    .result-status { font-size: 18px; font-weight: 700; }
    .timestamp { font-size: 12px; color: #475569; }
    body.dark-theme .timestamp { color: #94A3B8; }
    .disposal-text { font-size: 15px; color: #0F172A; margin-bottom: 14px; }
    body.dark-theme .disposal-text { color: #F8FAFC; }

    .safety-callout {
      background-color: rgba(217, 119, 6, 0.12);
      border: 1px solid rgba(217, 119, 6, 0.35);
      border-radius: 8px;
      padding: 10px 12px;
      font-size: 13px;
      font-weight: 600;
      margin-bottom: 14px;
    }

    .kiosk-reset-bar {
      margin-top: 14px;
      padding-top: 12px;
      border-top: 1px dashed var(--border-subtle);
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 12.5px;
      color: var(--text-muted);
      gap: 10px;
      flex-wrap: wrap;
    }

    .stats-row {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 12px;
    }

    .stat-pill {
      background-color: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: 10px;
      padding: 10px 14px;
      font-size: 13px;
      color: var(--text-muted);
    }

    .stat-pill strong {
      display: block;
      font-size: 15px;
      color: var(--text-main);
      margin-top: 2px;
    }

    .form-title {
      font-size: 18px;
      font-weight: 700;
      color: var(--text-main);
      padding-bottom: 14px;
      margin-bottom: 18px;
      border-bottom: 1px solid var(--border-subtle);
    }

    .section-header-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding-bottom: 14px;
      margin-bottom: 18px;
      border-bottom: 1px solid var(--border-subtle);
      gap: 12px;
      flex-wrap: wrap;
    }

    .form-title-inline {
      font-size: 18px;
      font-weight: 700;
      color: var(--text-main);
    }

    .form-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 18px;
    }

    .form-group {
      display: flex;
      flex-direction: column;
      gap: 6px;
    }

    .form-group.full-width { grid-column: 1 / -1; }

    label {
      font-size: 13.5px;
      font-weight: 600;
      color: var(--text-muted);
    }

    label span.req { color: #DC2626; }

    input, select {
      height: 48px;
      padding: 0 14px;
      border: 1px solid var(--border-subtle);
      border-radius: 10px;
      font-size: 14.5px;
      color: var(--text-main);
      background-color: var(--bg-subtle);
      transition: border-color 0.15s ease, box-shadow 0.15s ease;
    }

    input::placeholder { color: var(--text-subtle); }

    input:focus, select:focus {
      outline: none;
      border-color: var(--brand-primary);
      box-shadow: 0 0 0 3px rgba(21, 128, 61, 0.15);
    }

    .submit-btn {
      margin-top: 22px;
      width: 100%;
      height: 52px;
      background-color: var(--brand-primary);
      color: #FFFFFF;
      border: none;
      border-radius: 12px;
      font-size: 15.5px;
      font-weight: 600;
      cursor: pointer;
      transition: background-color 0.15s ease, transform 0.1s ease;
    }

    .submit-btn:hover { background-color: var(--brand-hover); }
    .submit-btn:active { transform: scale(0.995); }

    .dept-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
      gap: 10px;
    }

    .dept-chip {
      background-color: var(--bg-subtle);
      border: 1px solid var(--border-subtle);
      border-radius: 10px;
      padding: 10px 12px;
      display: flex;
      flex-direction: column;
      gap: 2px;
    }

    .dept-code {
      font-size: 11.5px;
      font-weight: 700;
      color: var(--brand-primary);
    }

    .dept-chip strong { font-size: 15px; color: var(--text-main); }
    .dept-chip small { font-size: 11.5px; color: var(--text-muted); }

    .badge-muted {
      font-size: 12px;
      color: var(--text-muted);
      background-color: var(--bg-subtle);
      border: 1px solid var(--border-subtle);
      padding: 4px 10px;
      border-radius: 999px;
    }

    .status-pill {
      display: inline-block;
      font-size: 11.5px;
      font-weight: 600;
      padding: 2px 8px;
      border-radius: 999px;
    }

    .pill-pending  { background: #FEF3C7; color: #92400E; }
    .pill-verified { background: #DCFCE7; color: #166534; }
    .pill-collected { background: #E0F2FE; color: #075985; }

    .privacy-note {
      font-size: 12px;
      color: var(--text-muted);
      margin-top: 2px;
    }

    .table-wrap { overflow-x: auto; }

    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 13.5px;
    }

    th, td {
      text-align: left;
      padding: 11px 12px;
      border-bottom: 1px solid var(--border-subtle);
    }

    th {
      background-color: var(--bg-subtle);
      color: var(--text-muted);
      font-weight: 600;
    }

    .footer-note {
      text-align: center;
      font-size: 12px;
      color: var(--text-muted);
      padding-top: 4px;
    }

    @media (max-width: 720px) {
      .summary-strip, .bin-guide { grid-template-columns: repeat(2, 1fr); }
    }

    @media (max-width: 640px) {
      .form-grid, .stats-row, .summary-strip, .bin-guide { grid-template-columns: 1fr; }
    }
  </style>
    """


def theme_script():
    return """
  <script>
    function applyTheme(theme) {
      const btn = document.getElementById("themeToggle");
      if (!btn) return;
      if (theme === "dark") {
        document.body.classList.add("dark-theme");
        btn.textContent = "Light Mode";
      } else {
        document.body.classList.remove("dark-theme");
        btn.textContent = "Dark Mode";
      }
    }

    function toggleTheme() {
      const isDark = document.body.classList.contains("dark-theme");
      const nextTheme = isDark ? "light" : "dark";
      localStorage.setItem("greenledger_theme", nextTheme);
      applyTheme(nextTheme);
    }

    applyTheme(localStorage.getItem("greenledger_theme") || "light");
  </script>
    """


def _render_error_banner(error):
    if not error:
        return ""
    return f"""
    <section class="error-banner" role="alert">
      <strong>Please check your input:</strong> {esc(error)}
    </section>
    """


def _render_result_card(result):
    if not result:
        return ""

    status = esc(result.get("status", "Result"))
    instruction = esc(result.get("instruction", ""))
    safety_note = esc(result.get("safety_note", ""))
    name = esc(result.get("name", "Unknown"))
    dept = esc(result.get("dept", ""))
    logged_by = f"{name} ({dept})" if dept else name
    weight = esc(result.get("weight", "0"))
    co2_saved = esc(result.get("co2_saved", "0"))
    timestamp = esc(result.get("timestamp", ""))

    raw_status = str(result.get("status", "")).lower()
    raw_color = str(result.get("color", "")).lower()

    if "not" in raw_status or "non" in raw_status or "general" in raw_status or "red" in raw_color:
        card_class = "result-card result-danger"
    elif "rinse" in raw_status or "prep" in raw_status or "amber" in raw_color or "yellow" in raw_color:
        card_class = "result-card result-warning"
    elif "e-waste" in raw_status or "blue" in raw_color:
        card_class = "result-card result-info"
    else:
        card_class = "result-card result-success"

    safety_html = f'<div class="safety-callout">{safety_note}</div>' if safety_note else ""

    return f"""
    <section class="{card_class}" id="kioskResultCard">
      <div class="result-header">
        <div class="result-status">Result: {status}</div>
        <span class="timestamp">Timestamp: {timestamp}</span>
      </div>

      <p class="disposal-text">
        <strong>Disposal Instruction:</strong> {instruction}
      </p>

      {safety_html}

      <div class="stats-row">
        <div class="stat-pill">
          Logged by
          <strong>{logged_by}</strong>
        </div>
        <div class="stat-pill">
          Weight
          <strong>{weight} kg</strong>
        </div>
        <div class="stat-pill">
          CO₂ Saved
          <strong class="co2-value">{co2_saved} kg</strong>
        </div>
      </div>

      <div class="kiosk-reset-bar">
        <span>Queued for <strong>Facility Management</strong> verification &bull; Kiosk resets in <strong id="kioskCountdown">10</strong>s</span>
        <a href="/" class="nav-pill">Done / Log Next Item</a>
      </div>
    </section>

    <script>
      (function() {{
        let seconds = 10;
        const el = document.getElementById("kioskCountdown");
        const card = document.getElementById("kioskResultCard");
        const timer = setInterval(() => {{
          seconds -= 1;
          if (el) el.textContent = seconds;
          if (seconds <= 0) {{
            clearInterval(timer);
            if (card) card.style.display = "none";
          }}
        }}, 1000);
      }})();
    </script>
    """


def _render_company_stats(stats):
    if not stats or not isinstance(stats, dict):
        return ""

    total_logs = stats.get("total_logs", 0)
    total_weight = stats.get("recycled_kg", 0)
    rejected_logs = stats.get("rejected_logs", 0)
    total_co2 = stats.get("total_co2_saved", 0)
    target_kg = stats.get("target_kg", 100.0)
    target_pct = stats.get("target_pct", 0.0)

    return f"""
    <section class="overview-card" aria-label="Overall Office Recycling Contribution">
      <div class="summary-strip">
        <div class="summary-item">
          <span>Total Items Logged</span>
          <strong>{esc(total_logs)}</strong>
        </div>
        <div class="summary-item">
          <span>Total Waste Diverted</span>
          <strong>{esc(total_weight)} kg</strong>
        </div>
        <div class="summary-item">
          <span>Total CO₂ Saved</span>
          <strong class="co2-value">{esc(total_co2)} kg</strong>
        </div>
        <div class="summary-item">
          <span>Contaminated / Rejected</span>
          <strong class="rejected-value">{esc(rejected_logs)} items</strong>
        </div>
      </div>

      <div class="goal-box">
        <div class="goal-header">
          <span>SMART Monthly Diversion Goal ({esc(total_weight)} / {esc(target_kg)} kg)</span>
          <strong>{esc(target_pct)}%</strong>
        </div>
        <div class="progress-track">
          <div class="progress-fill" style="width: {esc(target_pct)}%;"></div>
        </div>
      </div>
    </section>
    """


def _render_dept_leaderboard(stats):
    if not stats or not isinstance(stats, dict):
        return ""
    leaderboard = stats.get("dept_leaderboard", [])
    if not leaderboard:
        return ""

    pills = []
    for row in leaderboard:
        pills.append(f"""
        <div class="dept-chip">
          <span class="dept-code">{esc(row['department_code'])}</span>
          <strong>{esc(row['dept_kg'])} kg</strong>
          <small>{esc(row['dept_logs'])} logs</small>
        </div>
        """)

    return f"""
    <section class="form-card">
      <div class="section-header-row">
        <h2 class="form-title-inline">Department Participation (ESG Social Engagement)</h2>
        <span class="badge-muted">Ranked by Diverted Weight</span>
      </div>
      <div class="dept-grid">
        {"".join(pills)}
      </div>
    </section>
    """


def _render_recent_logs(stats):
    if not stats or not isinstance(stats, dict):
        return ""
    recent_logs = stats.get("recent_logs", [])
    if not recent_logs:
        return ""

    rows_html = []
    for row in recent_logs:
        masked_emp = mask_name(row["employee_name"])
        v_status = row["verification_status"]
        pill_cls = "pill-verified" if v_status == "Verified" else "pill-pending"
        rows_html.append(f"""
        <tr>
          <td>{esc(masked_emp)}</td>
          <td>{esc(row['department_code'])}</td>
          <td>{esc(row['category_code'])}</td>
          <td>{esc(row['weight_kg'])} kg</td>
          <td>{esc(row['classification_status'])}</td>
          <td><span class="status-pill {pill_cls}">{esc(v_status)}</span></td>
          <td>{esc(row['logged_at'])}</td>
        </tr>
        """)

    return f"""
    <section class="form-card">
      <div class="section-header-row">
        <div>
          <h2 class="form-title-inline">Recent Pantry Kiosk Logs</h2>
          <p class="privacy-note">Employee names masked on pantry tablet for privacy; verified by Facility Management &amp; HR.</p>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Employee</th>
              <th>Dept</th>
              <th>Category</th>
              <th>Weight</th>
              <th>Classification</th>
              <th>Audit Status</th>
              <th>Timestamp</th>
            </tr>
          </thead>
          <tbody>
            {"".join(rows_html)}
          </tbody>
        </table>
      </div>
    </section>
    """


def render_ecograb_page(
    departments=None,
    categories=None,
    conditions=None,
    stats=None,
    error=None,
    result=None,
    form_data=None,
):
    form_data = form_data or {}

    emp_val = esc(form_data.get("employee_name", ""))
    dept_val = form_data.get("department_code", "")
    cat_val = form_data.get("category_code", "")
    weight_val = esc(form_data.get("weight_kg", ""))
    cond_val = form_data.get("waste_condition", "")

    dept_options = render_options(departments, dept_val, "-- Select Department --")
    cat_options = render_options(categories, cat_val, "-- Select Category --")
    cond_options = render_options(conditions, cond_val, "-- Select Current Condition --")

    error_html = _render_error_banner(error)
    result_html = _render_result_card(result)
    stats_html = _render_company_stats(stats)
    leaderboard_html = _render_dept_leaderboard(stats)
    recent_logs_html = _render_recent_logs(stats)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>GreenLedger — Pantry Recycling Kiosk</title>
  {base_styles()}
</head>
<body>
  <header class="navbar">
    <div class="navbar-inner">
      <div class="brand-group">
        <div class="brand-icon">♻</div>
        <div>
          <div class="brand-title-row">
            <h1 class="brand-title">GreenLedger</h1>
            <span class="version-badge">Pantry Kiosk</span>
          </div>
          <p class="brand-subtitle">Cyberjaya Office Smart Recycling Classifier &amp; Ledger</p>
        </div>
      </div>
      <div class="nav-actions">
        <a href="/admin" class="nav-pill">Facility &amp; HR Portal</a>
        <button type="button" id="themeToggle" class="theme-toggle" onclick="toggleTheme()">
          Dark Mode
        </button>
      </div>
    </div>
  </header>

  <main class="container">
    {stats_html}
    {error_html}
    {result_html}

    <section class="form-card">
      <h2 class="form-title">Log Office Waste Item</h2>

      <div class="bin-guide" aria-label="Pantry Recycling Bin Color Guide">
        <div class="bin-pill bin-blue">
          <strong>PC &bull; Blue Bin</strong>
          Clean Paper &amp; Cardboard
        </div>
        <div class="bin-pill bin-orange">
          <strong>P &bull; Orange Bin</strong>
          Rinsed Plastics
        </div>
        <div class="bin-pill bin-brown">
          <strong>MG &bull; Brown Bin</strong>
          Rinsed Cans &amp; Glass
        </div>
        <div class="bin-pill bin-purple">
          <strong>OEW &bull; E-Waste Box</strong>
          Batteries &amp; Cables
        </div>
      </div>

      <form method="POST" action="/">
        <div class="form-grid">
          <div class="form-group">
            <label for="employee_name">Employee Name <span class="req">*</span></label>
            <input
              type="text"
              id="employee_name"
              name="employee_name"
              value="{emp_val}"
              placeholder="e.g. Azfar"
              required
            />
          </div>

          <div class="form-group">
            <label for="department_code">Department / Team Code <span class="req">*</span></label>
            <select id="department_code" name="department_code" required>
              {dept_options}
            </select>
          </div>

          <div class="form-group">
            <label for="category_code">Category Code <span class="req">*</span></label>
            <select id="category_code" name="category_code" required>
              {cat_options}
            </select>
          </div>

          <div class="form-group">
            <label for="weight_kg">Weight (in kg) <span class="req">*</span></label>
            <input
              type="number"
              step="any"
              id="weight_kg"
              name="weight_kg"
              value="{weight_val}"
              placeholder="e.g. 0.25"
              required
            />
          </div>

          <div class="form-group full-width">
            <label for="waste_condition">Waste Condition <span class="req">*</span></label>
            <select id="waste_condition" name="waste_condition" required>
              {cond_options}
            </select>
          </div>
        </div>

        <button type="submit" class="submit-btn">Classify &amp; Log Recyclable Item</button>
      </form>
    </section>

    {leaderboard_html}
    {recent_logs_html}

    <footer class="footer-note">
      Cyberjaya Office Sustainability Ledger &bull; Verified by Facility Management &amp; HR for MPSepang Collection &amp; Bursa Malaysia ESG Reporting.
    </footer>
  </main>

  {theme_script()}
</body>
</html>
"""