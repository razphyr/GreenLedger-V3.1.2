

from flask import render_template_string

ADMIN_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>GreenLedger — Office Admin & Audit</title>
  <style>
    :root {
      --bg: #f3f4f6;
      --card: #ffffff;
      --surface: #f9fafb;
      --text: #111827;
      --muted: #4b5563;
      --border: #d1d5db;
      --border-soft: #e5e7eb;
      --btn-gray-bg: #e5e7eb;
      --btn-gray-text: #111827;
      --msg-bg: #ecfdf5;
      --msg-text: #065f46;
      --err-bg: #fef2f2;
      --err-text: #991b1b;
    }
    body.dark {
      --bg: #0f172a;
      --card: #1e293b;
      --surface: #0f172a;
      --text: #f8fafc;
      --muted: #94a3b8;
      --border: #334155;
      --border-soft: #334155;
      --btn-gray-bg: #334155;
      --btn-gray-text: #f8fafc;
      --msg-bg: #064e3b;
      --msg-text: #d1fae5;
      --err-bg: #7f1d1d;
      --err-text: #fee2e2;
    }
    * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
    body { margin: 0; background: var(--bg); color: var(--text); padding: 20px; }
    .wrap { max-width: 1020px; margin: 0 auto; display: grid; gap: 16px; }
    .card { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 18px; }
    .topbar { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }
    .muted { color: var(--muted); }
    .btn {
      padding: 10px 14px; border-radius: 8px; border: none; font-weight: 700;
      cursor: pointer; text-decoration: none; font-size: 0.85rem; display: inline-block;
    }
    .btn-green { background: #059669; color: #fff; }
    .btn-blue { background: #2563eb; color: #fff; }
    .btn-gray { background: var(--btn-gray-bg); color: var(--btn-gray-text); border: 1px solid var(--border); }
    .btn-red { background: #dc2626; color: #fff; padding: 5px 9px; font-size: 0.78rem; }
    table { width: 100%; border-collapse: collapse; font-size: 0.86rem; }
    th, td { text-align: left; padding: 9px; border-bottom: 1px solid var(--border-soft); }
    .badge { padding: 3px 8px; border-radius: 999px; font-size: 0.75rem; font-weight: 700; }
    .b-verified { background: #d1fae5; color: #065f46; }
    .b-pending { background: #fef3c7; color: #92400e; }
    .b-flagged { background: #fee2e2; color: #991b1b; }
    .b-blocked { background: #e5e7eb; color: #374151; }
    body.dark .b-blocked { background: #334155; color: #e2e8f0; }
    input[type="number"], input[type="text"], input[type="password"] {
      padding: 9px 12px; border: 1px solid var(--border); border-radius: 8px;
      font-size: 0.9rem; background: var(--surface); color: var(--text);
    }
    .cat-strip { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 10px; }
    .cat-box { background: var(--surface); border: 1px solid var(--border-soft); border-radius: 10px; padding: 10px; }
  </style>
</head>
<body>
<div class="wrap">
  <div class="topbar">
    <div>
      <h2 style="margin:0;">GreenLedger Audit & Reconciliation Console</h2>
      <p class="muted" style="margin:2px 0 0; font-size:0.85rem;">
        Single-Role Office Admin • Physical Bin Check & Weight Reconciliation
      </p>
    </div>
    <div style="display:flex; gap:8px; flex-wrap:wrap;">
      <button type="button" class="btn btn-gray" onclick="toggleTheme()">🌓 Theme</button>
      <a class="btn btn-gray" href="/">← Back to Kiosk</a>
      {% if authenticated %}
      <a class="btn btn-blue" href="/export">Export ESG CSV</a>
      <a class="btn btn-gray" href="/admin/logout">Lock</a>
      {% endif %}
    </div>
  </div>

  {% if message %}
  <div class="card" style="background:var(--msg-bg); border-color:#059669; color:var(--msg-text); font-weight:600;">
    {{ message }}
  </div>
  {% endif %}

  {% if error %}
  <div class="card" style="background:var(--err-bg); border-color:#dc2626; color:var(--err-text); font-weight:600;">
    {{ error }}
  </div>
  {% endif %}

  {% if not authenticated %}
  <form class="card" method="POST" action="/admin" style="max-width:400px;">
    <h3 style="margin-top:0;">Office Coordinator Login</h3>
    <p class="muted" style="font-size:0.85rem;">Enter Admin PIN (Demo PIN: <strong>1234</strong>)</p>
    <input type="password" name="pin" placeholder="Enter PIN" required />
    <button type="submit" class="btn btn-green" style="margin-left:8px;">Unlock</button>
  </form>
  {% else %}

  <!-- Action 1 & 2: Verify Pending + Reconcile Actual Bag Weight -->
  <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap:16px;">
    <div class="card">
      <h3 style="margin-top:0;">1. Spot-Check & Verify Pantry Bins</h3>
      <p class="muted" style="font-size:0.85rem;">
        Pending / Flagged Logs: <strong>{{ stats.pending_count }}</strong> •
        Last Checked: <strong>{{ stats.last_verified }}</strong>
      </p>
      <form method="POST" action="/admin/verify">
        <button type="submit" class="btn btn-green">✓ Confirm Physical Check & Verify All</button>
      </form>
    </div>

    <div class="card">
      <h3 style="margin-top:0;">2. Close & Reconcile Cleared Bag</h3>
      <p class="muted" style="font-size:0.85rem;">
        Kiosk Estimated in Bin: <strong>{{ stats.current_bin_kg }} kg</strong>
        {% if stats.latest_audit %}
        • Last Accuracy: <strong>{{ stats.latest_audit.accuracy_pct }}%</strong>
        {% endif %}
      </p>
      <form method="POST" action="/admin/reconcile" style="display:flex; gap:8px; flex-wrap:wrap;">
        <input type="number" step="0.01" min="0.01" name="actual_bag_kg" placeholder="Actual bag kg" required style="width:140px;" />
        <input type="text" name="notes" placeholder="Optional note" style="flex:1; min-width:120px;" />
        <button type="submit" class="btn btn-blue">Reconcile & Clear</button>
      </form>
    </div>
  </div>

  <!-- Current Pre-Sorted Bin Breakdown -->
  <div class="card">
    <h3 style="margin-top:0;">Current Uncollected Stock by Bin Stream ({{ stats.current_bin_kg }} kg Total)</h3>
    <div class="cat-strip">
      {% for cat in stats.category_breakdown %}
      <div class="cat-box" style="border-left: 5px solid {{ cat.color }};">
        <div style="font-weight:700; font-size:0.88rem;">{{ cat.bin }}</div>
        <div class="muted" style="font-size:0.78rem;">{{ cat.name }}</div>
        <div style="font-size:1.15rem; font-weight:800; margin-top:4px;">{{ cat.kg }} kg</div>
      </div>
      {% endfor %}
    </div>
  </div>

  <!-- Bag Reconciliation Audit History -->
  <div class="card">
    <h3 style="margin-top:0;">Bag Reconciliation Audit History (Data Validity Proof)</h3>
    <table>
      <thead>
        <tr>
          <th>Cleared At</th>
          <th>Kiosk Estimated (kg)</th>
          <th>Actual Bag Weight (kg)</th>
          <th>Data Accuracy</th>
          <th>Notes</th>
        </tr>
      </thead>
      <tbody>
        {% for a in stats.audit_history %}
        <tr>
          <td>{{ a.cleared_at }}</td>
          <td>{{ a.est_logged_kg }} kg</td>
          <td>{{ a.actual_bag_kg }} kg</td>
          <td><span class="badge b-verified">{{ a.accuracy_pct }}%</span></td>
          <td>{{ a.notes or '—' }}</td>
        </tr>
        {% else %}
        <tr><td colspan="5" class="muted">No bag reconciliations recorded yet.</td></tr>
        {% endfor %}
      </tbody>
    </table>
  </div>

  <!-- Recent Kiosk Activity Log -->
  <div class="card">
    <h3 style="margin-top:0;">3. Recent Kiosk Activity Log</h3>
    <table>
      <thead>
        <tr>
          <th>ID</th>
          <th>Time</th>
          <th>Dept</th>
          <th>Item</th>
          <th>Qty</th>
          <th>Est. kg</th>
          <th>Audit Status</th>
          <th>Bin State</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        {% for row in stats.recent_logs %}
        <tr>
          <td>#{{ row.id }}</td>
          <td>{{ row.timestamp }}</td>
          <td><strong>{{ row.department_code }}</strong></td>
          <td>{{ row.item_label }}</td>
          <td>{{ row.quantity }}</td>
          <td>{{ row.est_weight_kg }} kg</td>
          <td>
            <span class="badge {% if row.verification_status == 'Verified' %}b-verified{% elif row.verification_status == 'Flagged' %}b-flagged{% elif row.verification_status == 'Blocked' %}b-blocked{% else %}b-pending{% endif %}">
              {{ row.verification_status }}
            </span>
          </td>
          <td>{{ row.collection_status }}</td>
          <td>
            <form method="POST" action="/admin/delete/{{ row.id }}" style="margin:0;">
              <button type="submit" class="btn btn-red">Delete</button>
            </form>
          </td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
  </div>
  {% endif %}
</div>

<script>
  if (localStorage.getItem('gl_theme') === 'dark') document.body.classList.add('dark');
  function toggleTheme() {
    document.body.classList.toggle('dark');
    localStorage.setItem('gl_theme', document.body.classList.contains('dark') ? 'dark' : 'light');
  }
</script>
</body>
</html>
"""


def render_admin(authenticated: bool, stats: dict, message: str = None, error: str = None):
    return render_template_string(
        ADMIN_TEMPLATE,
        authenticated=authenticated,
        stats=stats,
        message=message,
        error=error,
    )