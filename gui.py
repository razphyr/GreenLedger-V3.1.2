

from flask import render_template_string
from classifier import ITEM_CATALOG, VALID_DEPARTMENTS, BIN_INFO

KIOSK_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>GreenLedger — Office Recycling Kiosk</title>
  <style>
    :root {
      --bg: #f4f7f5;
      --card: #ffffff;
      --text: #111827;
      --muted: #4b5563;
      --border: #d1d5db;
      --accent: #059669;
      --accent-soft: #ecfdf5;
    }
    body.dark {
      --bg: #0f172a;
      --card: #1e293b;
      --text: #f8fafc;
      --muted: #94a3b8;
      --border: #334155;
      --accent: #10b981;
      --accent-soft: #064e3b;
    }
    * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
    body { margin: 0; background: var(--bg); color: var(--text); padding: 18px; }
    .container { max-width: 1020px; margin: 0 auto; display: grid; gap: 16px; }
    .topbar { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }
    .brand h1 { margin: 0; font-size: 1.55rem; color: var(--accent); }
    .brand p { margin: 2px 0 0; font-size: 0.85rem; color: var(--muted); }
    .trust-badge {
      background: var(--accent-soft); border: 1px solid var(--accent);
      color: var(--text); padding: 7px 14px; border-radius: 999px; font-size: 0.82rem; font-weight: 700;
    }
    .nav-btns { display: flex; gap: 8px; }
    .btn-ghost {
      background: var(--card); color: var(--text); border: 1px solid var(--border);
      padding: 8px 12px; border-radius: 8px; cursor: pointer; text-decoration: none; font-size: 0.85rem; font-weight: 600;
    }
    .card {
      background: var(--card); border: 1px solid var(--border);
      border-radius: 14px; padding: 18px; box-shadow: 0 2px 6px rgba(0,0,0,0.04);
    }
    .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; }
    .stat-box { background: var(--bg); border-radius: 10px; padding: 12px; border: 1px solid var(--border); }
    .stat-box .val { font-size: 1.35rem; font-weight: 800; color: var(--accent); }
    .stat-box .lbl { font-size: 0.78rem; color: var(--muted); margin-top: 2px; }
    .progress-wrap { margin-top: 12px; }
    .progress-lbl { display: flex; justify-content: space-between; font-size: 0.8rem; color: var(--muted); margin-bottom: 4px; font-weight: 600; }
    .bar-bg { height: 10px; background: var(--border); border-radius: 999px; overflow: hidden; }
    .bar-fill { height: 100%; background: var(--accent); transition: width 0.3s; }

    /* Bin Color Quick Reference */
    .bin-strip { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 8px; margin-top: 12px; }
    .bin-pill {
      display: flex; align-items: center; gap: 8px; padding: 8px 10px;
      border-radius: 8px; background: var(--bg); border: 1px solid var(--border); font-size: 0.8rem;
    }
    .dot { width: 12px; height: 12px; border-radius: 50%; flex-shrink: 0; }

    /* Step Tiles */
    .step-title { font-weight: 700; font-size: 0.96rem; margin: 0 0 10px; }
    .search-box {
      width: 100%; padding: 12px 14px; border-radius: 10px; border: 2px solid var(--border);
      background: var(--bg); color: var(--text); font-size: 0.98rem; margin-bottom: 12px;
    }
    .search-box:focus { outline: none; border-color: var(--accent); }
    .item-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(185px, 1fr)); gap: 10px; }
    .tile {
      border: 2px solid var(--border); background: var(--bg); color: var(--text);
      border-radius: 12px; padding: 12px; text-align: left; cursor: pointer; transition: 0.15s;
    }
    .tile:hover { border-color: var(--accent); }
    .tile.selected { border-color: var(--accent); background: var(--accent-soft); }
    .tile .icon { font-size: 1.45rem; }
    .tile .name { font-weight: 700; font-size: 0.9rem; margin-top: 4px; }
    .tile .meta { font-size: 0.75rem; color: var(--muted); margin-top: 2px; }

    .clean-gate {
      margin-top: 14px; padding: 14px; border-radius: 12px;
      border: 2px dashed #f59e0b; background: rgba(245, 158, 11, 0.08); display: none;
    }
    .clean-btns { display: flex; gap: 10px; margin-top: 8px; flex-wrap: wrap; }
    .pill-btn {
      padding: 10px 16px; border-radius: 999px; border: 2px solid var(--border);
      background: var(--bg); color: var(--text); font-weight: 700; cursor: pointer;
    }
    .pill-btn.active-yes { border-color: #059669; background: #059669; color: #fff; }
    .pill-btn.active-no { border-color: #dc2626; background: #dc2626; color: #fff; }

    .dept-grid { display: flex; flex-wrap: wrap; gap: 8px; }
    .dept-pill {
      padding: 10px 14px; border-radius: 10px; border: 2px solid var(--border);
      background: var(--bg); color: var(--text); font-weight: 700; cursor: pointer;
    }
    .dept-pill:hover { border-color: var(--accent); }
    .dept-pill.selected { border-color: var(--accent); background: var(--accent); color: #fff; }

    .qty-row { display: flex; align-items: center; gap: 10px; margin-top: 14px; flex-wrap: wrap; }
    .qty-btn {
      width: 38px; height: 38px; border-radius: 8px; border: 1px solid var(--border);
      background: var(--bg); color: var(--text); font-size: 1.2rem; font-weight: 700; cursor: pointer;
    }
    .submit-btn {
      width: 100%; margin-top: 16px; padding: 14px; border: none; border-radius: 12px;
      background: var(--accent); color: #fff; font-size: 1.05rem; font-weight: 800; cursor: pointer;
    }
    .submit-btn:hover { opacity: 0.94; }
    .result-banner {
      padding: 18px; border-radius: 12px; color: #fff;
    }
    .leader-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(110px, 1fr)); gap: 8px; }
    .leader-card {
      background: var(--bg); border: 1px solid var(--border); border-radius: 10px; padding: 12px 10px; text-align: center;
    }
    .leader-card.highlight {
      border: 2px solid var(--accent);
      background: var(--accent-soft);
    }
  </style>
</head>
<body>
<div class="container">
  <div class="topbar">
    <div class="brand">
      <h1>GreenLedger Office Kiosk</h1>
      <p>3-Tap Sorting Guide & Verified Workplace ESG Ledger</p>
    </div>
    <div class="trust-badge">
      ✓ Physically Checked by Admin: {{ stats.last_verified }}
    </div>
    <div class="nav-btns">
      <button type="button" class="btn-ghost" onclick="toggleTheme()">🌓 Theme</button>
      <a class="btn-ghost" href="/admin">Admin Audit</a>
    </div>
  </div>

  <!-- Live Transparency & Audit Strip -->
  <div class="card">
    <div class="stats-grid">
      <div class="stat-box">
        <div class="val">{{ stats.total_diverted_kg }} kg</div>
        <div class="lbl">Clean Recyclables Diverted</div>
      </div>
      <div class="stat-box">
        <div class="val">{{ stats.total_co2_kg }} kg</div>
        <div class="lbl">Estimated CO₂ Avoided</div>
      </div>
      <div class="stat-box">
        <div class="val" style="color:#dc2626;">{{ stats.contamination_blocked }}</div>
        <div class="lbl">Contaminated Items Blocked</div>
      </div>
      <div class="stat-box">
        <div class="val">
          {% if stats.latest_audit %}{{ stats.latest_audit.accuracy_pct }}%{% else %}Pending{% endif %}
        </div>
        <div class="lbl">Bag Reconciliation Accuracy</div>
      </div>
    </div>

    <div class="progress-wrap">
      <div class="progress-lbl">
        <span>Current Pantry Bin Level: {{ stats.current_bin_kg }} / {{ stats.bin_capacity_kg }} kg</span>
        <span>{{ stats.bin_pct }}% Full {% if stats.bin_pct >= 85 %}(Collection Soon){% endif %}</span>
      </div>
      <div class="bar-bg"><div class="bar-fill" style="width: {{ stats.bin_pct }}%;"></div></div>
    </div>

    <div class="bin-strip">
      {% for code, info in bin_info.items() %}
      <div class="bin-pill">
        <span class="dot" style="background: {{ info.color }};"></span>
        <span><strong>{{ info.bin }}:</strong> {{ info.name }}</span>
      </div>
      {% endfor %}
    </div>
  </div>

  {% if error %}
  <div class="result-banner" style="background:#dc2626;">
    <strong>Action Needed:</strong> {{ error }}
  </div>
  {% endif %}

  {% if result %}
  <!-- Post-Submission View: Bin Result + Department Leaderboard -->
  <div class="result-banner" style="background: {{ result.bin_color }};">
    <div style="font-size:1.25rem; font-weight:800;">
      {% if result.accepted %}✓ Drop in {{ result.bin_name }}{% else %}⚠ Do Not Recycle — Contamination Blocked{% endif %}
    </div>
    <p style="margin:6px 0;">{{ result.guidance }}</p>
    <div style="font-size:0.86rem; opacity:0.95; margin-top:8px;">
      Logged: {{ result.quantity }}x {{ result.item_label }} ({{ result.department_code }}) •
      Returning to form in <span id="cd">6</span>s...
      <a href="/" style="color:#fff; font-weight:800; margin-left:10px; text-decoration:underline;">Log Next Item Now →</a>
    </div>
  </div>

  <div class="card">
    <p class="step-title">Department Participation Leaderboard (Clean Diverted kg • Monthly Goal: {{ stats.monthly_goal_kg }} kg)</p>
    <div class="leader-grid">
      {% for d in stats.leaderboard %}
      <div class="leader-card {% if d.code == result.department_code %}highlight{% endif %}">
        <div style="font-weight:800;">{{ d.code }}</div>
        <div style="color:var(--accent); font-weight:700;">{{ d.kg }} kg</div>
        <div style="font-size:0.75rem; color:var(--muted);">{{ d.drops }} {{ 'drop' if d.drops == 1 else 'drops' }}</div>
      </div>
      {% endfor %}
    </div>
  </div>

  <!-- Countdown Timer Script -->
  <script>
    let sec = 23;
    const timer = setInterval(() => {
      sec--;
      const el = document.getElementById('cd');
      if (el) el.innerText = sec;
      if (sec <= 0) {
        clearInterval(timer);
        window.location.href = '/';
      }
    }, 1000);
  </script>
  {% else %}
  <!-- Default View: 3-Tap Decision Kiosk Form -->
  <form class="card" method="POST" action="/" onsubmit="return validateForm()">
    <input type="hidden" name="item_id" id="item_id" />
    <input type="hidden" name="department_code" id="department_code" />
    <input type="hidden" name="is_clean" id="is_clean" value="yes" />
    <input type="hidden" name="quantity" id="quantity" value="1" />

    <p class="step-title">1. Tap or Search Your Item (Under 8 Seconds)</p>
    <input type="text" class="search-box" id="searchInput" onkeyup="filterItems()"
           placeholder="Search item (e.g., bubble tea cup, A4 paper, food box, battery)..." />

    <div class="item-grid" id="itemGrid">
      {% for item in catalog %}
      <button type="button" class="tile" data-id="{{ item.id }}"
              data-keywords="{{ item.keywords }} {{ item.label|lower }}"
              data-clean="{{ 'true' if item.requires_clean_check else 'false' }}"
              onclick="selectItem(this)">
        <div class="icon">{{ item.icon }}</div>
        <div class="name">{{ item.label }}</div>
        <div class="meta">~{{ item.unit_weight_kg }} kg / unit • {{ bin_info[item.category].bin }}</div>
      </button>
      {% endfor %}
    </div>

    <!-- Step 2: Contamination filter -->
    <div class="clean-gate" id="cleanGate">
      <strong>2. Quick Contamination Check: Is it empty and free of food scraps / oil?</strong>
      <div class="clean-btns">
        <button type="button" class="pill-btn active-yes" id="btnYes" onclick="setClean('yes')">
          ✓ Yes, Clean & Empty
        </button>
        <button type="button" class="pill-btn" id="btnNo" onclick="setClean('no')">
          ✕ No, Has Food / Liquid
        </button>
      </div>
    </div>

    <!-- Step 3: One-Tap Department -->
    <p class="step-title" style="margin-top:16px;">3. Tap Your Department</p>
    <div class="dept-grid">
      {% for code, name in departments.items() %}
      <button type="button" class="dept-pill" data-code="{{ code }}" title="{{ name }}" onclick="selectDept(this)">
        {{ code }}
      </button>
      {% endfor %}
    </div>

    <div class="qty-row">
      <span style="font-weight:700; font-size:0.9rem;">Quantity:</span>
      <button type="button" class="qty-btn" onclick="changeQty(-1)">−</button>
      <span id="qtyDisplay" style="font-weight:800; min-width:24px; text-align:center;">1</span>
      <button type="button" class="qty-btn" onclick="changeQty(1)">+</button>
      <span style="font-size:0.8rem; color:var(--muted);">(No scale needed — standard unit weight applied)</span>
    </div>

    <button type="submit" class="submit-btn">Check Bin & Log Item →</button>
  </form>
  {% endif %}
</div>

<script>
  if (localStorage.getItem('gl_theme') === 'dark') document.body.classList.add('dark');
  function toggleTheme() {
    document.body.classList.toggle('dark');
    localStorage.setItem('gl_theme', document.body.classList.contains('dark') ? 'dark' : 'light');
  }
  function filterItems() {
    const q = document.getElementById('searchInput').value.toLowerCase();
    document.querySelectorAll('.tile').forEach(el => {
      el.style.display = el.dataset.keywords.includes(q) ? 'block' : 'none';
    });
  }
  function selectItem(btn) {
    document.querySelectorAll('.tile').forEach(t => t.classList.remove('selected'));
    btn.classList.add('selected');
    document.getElementById('item_id').value = btn.dataset.id;
    const gate = document.getElementById('cleanGate');
    gate.style.display = btn.dataset.clean === 'true' ? 'block' : 'none';
    setClean('yes');
  }
  function setClean(val) {
    document.getElementById('is_clean').value = val;
    document.getElementById('btnYes').className = 'pill-btn' + (val === 'yes' ? ' active-yes' : '');
    document.getElementById('btnNo').className = 'pill-btn' + (val === 'no' ? ' active-no' : '');
  }
  function selectDept(btn) {
    document.querySelectorAll('.dept-pill').forEach(d => d.classList.remove('selected'));
    btn.classList.add('selected');
    document.getElementById('department_code').value = btn.dataset.code;
  }
  function changeQty(delta) {
    let q = parseInt(document.getElementById('quantity').value) + delta;
    if (q < 1) q = 1;
    if (q > 50) q = 50;
    document.getElementById('quantity').value = q;
    document.getElementById('qtyDisplay').innerText = q;
  }
  function validateForm() {
    if (!document.getElementById('item_id').value) {
      alert('Step 1: Please tap or search for an item first.');
      return false;
    }
    if (!document.getElementById('department_code').value) {
      alert('Step 3: Please tap your department.');
      return false;
    }
    return true;
  }
</script>
</body>
</html>
"""


  ############################ the only part has javascript I think

def render_kiosk(stats, result=None, error=None):
    return render_template_string(
        KIOSK_TEMPLATE,
        stats=stats,
        catalog=ITEM_CATALOG,
        departments=VALID_DEPARTMENTS,
        bin_info=BIN_INFO,
        result=result,
        error=error,
    )