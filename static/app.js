/**
 * app.js — Group Expense Splitter SPA
 *
 * Single-page application logic using vanilla JS and the Fetch API.
 * All pages are rendered dynamically into #main-content.
 *
 * Pages: dashboard · members · expenses · balances · charts
 */

'use strict';

// ── Constants ────────────────────────────────────────────────────────────────

const CATEGORIES = ['Food', 'Travel', 'Utilities', 'Entertainment', 'Shopping', 'Other'];

/** Avatar gradient pairs, chosen by name initial */
const GRADIENTS = [
  ['#0D9488', '#0891B2'],  // teal → cyan
  ['#6366F1', '#8B5CF6'],  // indigo → violet
  ['#EC4899', '#F43F5E'],  // pink → rose
  ['#F59E0B', '#EF4444'],  // amber → red
  ['#10B981', '#0D9488'],  // emerald → teal
  ['#0891B2', '#6366F1'],  // cyan → indigo
];

// ── State ────────────────────────────────────────────────────────────────────

let currentPage = 'dashboard';

// ── API Helper ────────────────────────────────────────────────────────────────

const api = {
  async _request(method, path, body = null) {
    const opts = { method, headers: { 'Content-Type': 'application/json' } };
    if (body !== null) opts.body = JSON.stringify(body);
    const res  = await fetch(path, opts);
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || `Request failed (${res.status})`);
    return data;
  },
  get:  (path)       => api._request('GET',    path),
  post: (path, body) => api._request('POST',   path, body),
  del:  (path)       => api._request('DELETE', path),
};

// ── Utilities ─────────────────────────────────────────────────────────────────

/** Format a number as a dollar string, always 2 dp */
function fmt$(n) {
  return '$' + Math.abs(parseFloat(n)).toFixed(2);
}

/** Format YYYY-MM-DD to "Jun 1, 2026" */
function fmtDate(d) {
  if (!d) return '—';
  const months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  const [y, m, day] = d.split('-');
  return `${months[parseInt(m, 10) - 1]} ${parseInt(day, 10)}, ${y}`;
}

/** Return 1–2 uppercase initials for a name */
function initials(name) {
  return (name || '?').split(' ').slice(0, 2).map(w => w[0]).join('').toUpperCase();
}

/** Pick a CSS gradient string for a name, based on its first char code */
function gradientFor(name) {
  const idx = (name.charCodeAt(0) || 0) % GRADIENTS.length;
  const [c1, c2] = GRADIENTS[idx];
  return `linear-gradient(135deg, ${c1}, ${c2})`;
}

/**
 * Render an avatar circle.
 * @param {string} name
 * @param {number} size  pixel diameter
 * @param {number} fs    font-size px
 */
function avatar(name, size = 40, fs = 15) {
  return `<div class="avatar" style="width:${size}px;height:${size}px;font-size:${fs}px;background:${gradientFor(name)}"
               title="${name}">${initials(name)}</div>`;
}

/** Return a styled category badge element */
function badge(cat) {
  const slug = (cat || 'other').toLowerCase().replace(/\s+/g, '');
  const cls  = ['food','travel','utilities','entertainment','shopping','settlement'].includes(slug)
    ? `badge-${slug}` : 'badge-other';
  return `<span class="badge ${cls}">${cat || 'Other'}</span>`;
}

/** Return CSS class string for a balance amount */
function balanceClass(n) {
  if (n >  0.005) return 'positive';
  if (n < -0.005) return 'negative';
  return 'neutral';
}

// ── Toast ─────────────────────────────────────────────────────────────────────

/**
 * Display a transient notification.
 * @param {string} msg
 * @param {'success'|'error'|'info'} type
 */
function toast(msg, type = 'success') {
  const icons   = { success: '✓', error: '✗', info: 'ℹ' };
  const el      = document.createElement('div');
  el.className  = `toast toast-${type}`;
  el.innerHTML  = `<span class="toast-icon">${icons[type] || 'ℹ'}</span><span>${msg}</span>`;
  document.getElementById('toast-container').appendChild(el);
  requestAnimationFrame(() => el.classList.add('show'));
  setTimeout(() => {
    el.classList.remove('show');
    setTimeout(() => el.remove(), 400);
  }, 3600);
}

// ── Modal ─────────────────────────────────────────────────────────────────────

function openModal(html) {
  const overlay = document.getElementById('modal-overlay');
  document.getElementById('modal-box').innerHTML = html;
  overlay.classList.remove('hidden');
  // Force reflow so CSS transition fires
  overlay.offsetHeight; // eslint-disable-line no-unused-expressions
  overlay.classList.add('visible');
}

function closeModal() {
  const overlay = document.getElementById('modal-overlay');
  overlay.classList.remove('visible');
  setTimeout(() => overlay.classList.add('hidden'), 280);
}

// ── Router ────────────────────────────────────────────────────────────────────

/**
 * Navigate to a named page, updating the active nav item and rendering content.
 * @param {string} page
 */
function navigate(page) {
  currentPage = page;

  // Update active nav state
  document.querySelectorAll('.nav-item').forEach(el => {
    el.classList.toggle('active', el.dataset.page === page);
  });

  // Show spinner while loading
  const main = document.getElementById('main-content');
  main.innerHTML = '<div class="loading-spinner"><div class="spinner"></div></div>';

  // Render the requested page
  switch (page) {
    case 'dashboard': renderDashboard(main); break;
    case 'members':   renderMembers(main);   break;
    case 'expenses':  renderExpenses(main);  break;
    case 'balances':  renderBalances(main);  break;
    case 'charts':    renderCharts(main);    break;
    default: main.innerHTML = '<div class="error-state">Unknown page.</div>';
  }
}

// ── DASHBOARD ─────────────────────────────────────────────────────────────────

async function renderDashboard(container) {
  try {
    const [stats, expenses, balData] = await Promise.all([
      api.get('/api/stats'),
      api.get('/api/expenses'),
      api.get('/api/balances'),
    ]);

    // Five most-recent non-settlement expenses, newest first
    const recent = expenses
      .filter(e => e.category.toLowerCase() !== 'settlement')
      .slice(-5)
      .reverse();

    container.innerHTML = `
      <div class="page-header">
        <div>
          <h1 class="page-title">Dashboard</h1>
          <p class="page-subtitle">Overview of your group expenses</p>
        </div>
      </div>

      <div class="stats-grid">
        ${statCard('Members',    stats.members_count,  '👥', 'teal')}
        ${statCard('Total Spent','$' + stats.total_spent.toFixed(2), '💸', 'teal')}
        ${statCard('Expenses',   stats.expenses_count, '🧾', 'blue')}
        ${statCard('Outstanding','$' + stats.outstanding_amount.toFixed(2), '⚖️',
                   stats.outstanding_amount > 0 ? 'red' : 'green')}
      </div>

      <div class="two-col-grid">
        <!-- Recent expenses -->
        <div class="card">
          <div class="card-header">
            <span class="card-title">Recent Expenses</span>
            <button class="btn btn-ghost btn-sm" onclick="navigate('expenses')">View all</button>
          </div>
          ${recent.length === 0
            ? `<div class="empty-state"><span>🧾</span><p>No expenses yet</p></div>`
            : `<div class="recent-list">
                ${recent.map(e => `
                  <div class="recent-item">
                    <div class="recent-left">
                      ${avatar(e.payer, 34, 13)}
                      <div>
                        <div class="recent-desc">${esc(e.description)}</div>
                        <div class="recent-meta">${esc(e.payer)} · ${fmtDate(e.date)}</div>
                      </div>
                    </div>
                    <div class="recent-right">
                      <div class="recent-amount">${fmt$(e.amount)}</div>
                      ${badge(e.category)}
                    </div>
                  </div>
                `).join('')}
              </div>`}
        </div>

        <!-- Outstanding debts -->
        <div class="card">
          <div class="card-header">
            <span class="card-title">Outstanding Debts</span>
            <button class="btn btn-ghost btn-sm" onclick="navigate('balances')">Settle</button>
          </div>
          ${balData.transactions.length === 0
            ? `<div class="empty-state"><span>🎉</span><p>All settled up!</p></div>`
            : `<div class="debts-list">
                ${balData.transactions.slice(0, 6).map(t => `
                  <div class="debt-item">
                    <div class="debt-persons">
                      ${avatar(t.from, 30, 11)}
                      <div class="debt-arrow">→</div>
                      ${avatar(t.to, 30, 11)}
                    </div>
                    <div class="debt-info">
                      <span class="debt-from">${esc(t.from)}</span>
                      <span class="debt-label">owes</span>
                      <span class="debt-to">${esc(t.to)}</span>
                    </div>
                    <div class="debt-amount">${fmt$(t.amount)}</div>
                  </div>
                `).join('')}
                ${balData.transactions.length > 6
                  ? `<div class="more-label">+${balData.transactions.length - 6} more</div>` : ''}
              </div>`}
        </div>
      </div>
    `;
  } catch (err) {
    container.innerHTML = `<div class="error-state">Failed to load dashboard: ${esc(err.message)}</div>`;
  }
}

function statCard(label, value, icon, color) {
  const palette = {
    teal:  { bg: 'rgba(13,148,136,0.14)',  text: '#2DD4BF' },
    blue:  { bg: 'rgba(59,130,246,0.14)',  text: '#60A5FA' },
    red:   { bg: 'rgba(244,63,94,0.14)',   text: '#F87171' },
    green: { bg: 'rgba(16,185,129,0.14)', text: '#34D399' },
    gray:  { bg: 'rgba(100,116,139,0.14)',text: '#94A3B8' },
  };
  const c = palette[color] || palette.teal;
  return `
    <div class="stat-card" onclick="navigate('${label.toLowerCase()}')">
      <div class="stat-icon" style="background:${c.bg}">${icon}</div>
      <div class="stat-value" style="color:${c.text}">${value}</div>
      <div class="stat-label">${label}</div>
    </div>`;
}

// ── MEMBERS ───────────────────────────────────────────────────────────────────

async function renderMembers(container) {
  try {
    const members = await api.get('/api/members');

    container.innerHTML = `
      <div class="page-header">
        <div>
          <h1 class="page-title">Members</h1>
          <p class="page-subtitle">${members.length} member${members.length !== 1 ? 's' : ''} in the group</p>
        </div>
        <button id="add-member-btn" class="btn btn-primary" onclick="openAddMemberModal()">+ Add Member</button>
      </div>

      ${members.length === 0
        ? `<div class="card empty-card">
            <div class="empty-state-lg">
              <div class="empty-icon">👥</div>
              <h3>No members yet</h3>
              <p>Add your first group member to get started.</p>
              <button class="btn btn-primary" onclick="openAddMemberModal()">+ Add Member</button>
            </div>
          </div>`
        : `<div class="members-grid" id="members-grid">
            ${members.map(name => memberCard(name)).join('')}
          </div>`}
    `;
  } catch (err) {
    container.innerHTML = `<div class="error-state">${esc(err.message)}</div>`;
  }
}

function memberCard(name) {
  const safeId = name.replace(/[^a-zA-Z0-9]/g, '-');
  return `
    <div class="member-card" id="mc-${safeId}">
      ${avatar(name, 56, 22)}
      <div class="member-name">${esc(name)}</div>
      <button class="btn btn-danger btn-sm" onclick="confirmRemoveMember('${esc(name)}')">
        Remove
      </button>
    </div>`;
}

function openAddMemberModal() {
  openModal(`
    <div class="modal-header">
      <h2 class="modal-title">Add Member</h2>
      <button class="modal-close" onclick="closeModal()" aria-label="Close">✕</button>
    </div>
    <form onsubmit="submitAddMember(event)">
      <div class="form-group">
        <label class="form-label" for="inp-member-name">Full Name</label>
        <input id="inp-member-name" class="form-input" type="text"
               placeholder="e.g. Alice Smith" autocomplete="off" autofocus required />
      </div>
      <div class="form-actions">
        <button type="button" class="btn btn-ghost" onclick="closeModal()">Cancel</button>
        <button type="submit" class="btn btn-primary">Add Member</button>
      </div>
    </form>
  `);
}

async function submitAddMember(e) {
  e.preventDefault();
  const name = document.getElementById('inp-member-name').value.trim();
  if (!name) return;
  try {
    await api.post('/api/members', { name });
    closeModal();
    toast(`${name} added to the group!`);
    navigate('members');
  } catch (err) {
    toast(err.message, 'error');
  }
}

function confirmRemoveMember(name) {
  openModal(`
    <div class="modal-header">
      <h2 class="modal-title">Remove Member</h2>
      <button class="modal-close" onclick="closeModal()" aria-label="Close">✕</button>
    </div>
    <div class="confirm-body">
      ${avatar(name, 56, 22)}
      <p>Are you sure you want to remove <strong>${esc(name)}</strong> from the group?</p>
      <p class="confirm-note">Their expense history will be preserved for record-keeping.</p>
    </div>
    <div class="form-actions">
      <button class="btn btn-ghost" onclick="closeModal()">Cancel</button>
      <button class="btn btn-danger" onclick="doRemoveMember('${esc(name)}')">Remove</button>
    </div>
  `);
}

async function doRemoveMember(name) {
  try {
    await api.del(`/api/members/${encodeURIComponent(name)}`);
    closeModal();
    toast(`${name} removed from group`);
    navigate('members');
  } catch (err) {
    toast(err.message, 'error');
  }
}

// ── EXPENSES ──────────────────────────────────────────────────────────────────

async function renderExpenses(container) {
  try {
    const [expenses, members] = await Promise.all([
      api.get('/api/expenses'),
      api.get('/api/members'),
    ]);

    const real = expenses.filter(e => e.category.toLowerCase() !== 'settlement');
    const canAdd = members.length >= 2;

    container.innerHTML = `
      <div class="page-header">
        <div>
          <h1 class="page-title">Expenses</h1>
          <p class="page-subtitle">${real.length} expense${real.length !== 1 ? 's' : ''} recorded</p>
        </div>
        ${canAdd
          ? `<button class="btn btn-primary" onclick="openAddExpenseModal()">+ Add Expense</button>`
          : `<span class="hint-text">Add at least 2 members first</span>`}
      </div>

      ${real.length === 0
        ? `<div class="card empty-card">
            <div class="empty-state-lg">
              <div class="empty-icon">🧾</div>
              <h3>No expenses yet</h3>
              <p>${canAdd
                ? 'Add your first expense to start tracking shared costs.'
                : 'Add at least 2 members before logging expenses.'}</p>
              ${canAdd
                ? `<button class="btn btn-primary" onclick="openAddExpenseModal()">+ Add Expense</button>`
                : `<button class="btn btn-primary" onclick="navigate('members')">Go to Members</button>`}
            </div>
          </div>`
        : `<div class="card">
            <div class="table-container">
              <table>
                <thead>
                  <tr>
                    <th>#</th>
                    <th>Date</th>
                    <th>Paid By</th>
                    <th>Description</th>
                    <th>Category</th>
                    <th>Amount</th>
                    <th>Split</th>
                    <th>Per Person</th>
                  </tr>
                </thead>
                <tbody>
                  ${real.map(e => `
                    <tr>
                      <td class="id-cell">#${e.id}</td>
                      <td>${fmtDate(e.date)}</td>
                      <td>
                        <div class="payer-cell">
                          ${avatar(e.payer, 28, 11)}
                          <span>${esc(e.payer)}</span>
                        </div>
                      </td>
                      <td class="desc-cell">${esc(e.description)}</td>
                      <td>${badge(e.category)}</td>
                      <td class="amount-cell">${fmt$(e.amount)}</td>
                      <td class="split-cell">${e.split_among.map(esc).join(', ')}</td>
                      <td class="per-cell">${fmt$(e.amount / e.split_among.length)}</td>
                    </tr>
                  `).join('')}
                </tbody>
              </table>
            </div>
          </div>`}
    `;
  } catch (err) {
    container.innerHTML = `<div class="error-state">${esc(err.message)}</div>`;
  }
}

async function openAddExpenseModal() {
  let members;
  try {
    members = await api.get('/api/members');
  } catch (err) {
    toast('Could not load members', 'error');
    return;
  }

  const today = new Date().toISOString().split('T')[0];

  openModal(`
    <div class="modal-header">
      <h2 class="modal-title">Add Expense</h2>
      <button class="modal-close" onclick="closeModal()" aria-label="Close">✕</button>
    </div>
    <form id="add-expense-form" onsubmit="submitAddExpense(event)">

      <div class="form-row">
        <div class="form-group">
          <label class="form-label" for="exp-payer">Paid by</label>
          <select id="exp-payer" class="form-select" required onchange="lockPayerCheckbox(this.value)">
            <option value="">Select payer…</option>
            ${members.map(m => `<option value="${esc(m)}">${esc(m)}</option>`).join('')}
          </select>
        </div>
        <div class="form-group">
          <label class="form-label" for="exp-amount">Amount (USD)</label>
          <input id="exp-amount" class="form-input" type="number"
                 step="0.01" min="0.01" placeholder="0.00" required />
        </div>
      </div>

      <div class="form-group">
        <label class="form-label" for="exp-desc">Description</label>
        <input id="exp-desc" class="form-input" type="text"
               placeholder="e.g. Dinner at the sushi restaurant" required />
      </div>

      <div class="form-row">
        <div class="form-group">
          <label class="form-label" for="exp-category">Category</label>
          <select id="exp-category" class="form-select" required>
            ${CATEGORIES.map(c => `<option value="${c}">${c}</option>`).join('')}
          </select>
        </div>
        <div class="form-group">
          <label class="form-label" for="exp-date">Date</label>
          <input id="exp-date" class="form-input" type="date" value="${today}" required />
        </div>
      </div>

      <div class="form-group">
        <label class="form-label">Split Among
          <span class="form-hint"> · payer is always included</span>
        </label>
        <div class="split-grid" id="split-grid">
          ${members.map(m => `
            <label class="split-item">
              <input type="checkbox" value="${esc(m)}" name="split" checked />
              <div class="split-card">
                ${avatar(m, 26, 10)}
                <span>${esc(m)}</span>
                <div class="split-check">✓</div>
              </div>
            </label>
          `).join('')}
        </div>
        <div style="margin-top:8px">
          <button type="button" class="btn btn-ghost btn-sm" onclick="toggleAllSplit()">Toggle All</button>
        </div>
      </div>

      <div class="form-actions">
        <button type="button" class="btn btn-ghost" onclick="closeModal()">Cancel</button>
        <button type="submit" class="btn btn-primary">Add Expense</button>
      </div>
    </form>
  `);
}

async function submitAddExpense(e) {
  e.preventDefault();
  const payer       = document.getElementById('exp-payer').value;
  const amount      = parseFloat(document.getElementById('exp-amount').value);
  const description = document.getElementById('exp-desc').value.trim();
  const category    = document.getElementById('exp-category').value;
  const date        = document.getElementById('exp-date').value;
  const splitAmong  = [...document.querySelectorAll('#split-grid input[type="checkbox"]:checked')]
                        .map(cb => cb.value);

  if (!splitAmong.length) {
    toast('Select at least one person to split with', 'error');
    return;
  }

  try {
    await api.post('/api/expenses', { payer, amount, description, category, date, split_among: splitAmong });
    closeModal();
    toast('Expense added successfully!');
    navigate('expenses');
  } catch (err) {
    toast(err.message, 'error');
  }
}

/** Toggle all "split among" checkboxes, but never uncheck the payer */
function toggleAllSplit() {
  const boxes      = [...document.querySelectorAll('#split-grid input[type="checkbox"]:not(:disabled)')];
  const allChecked = boxes.every(b => b.checked);
  boxes.forEach(b => (b.checked = !allChecked));
}

/**
 * Lock the payer's own checkbox so they can't be excluded from their own split.
 * Called whenever the "Paid by" dropdown changes.
 */
function lockPayerCheckbox(payerName) {
  document.querySelectorAll('#split-grid .split-item').forEach(item => {
    const cb   = item.querySelector('input[type="checkbox"]');
    const card = item.querySelector('.split-card');
    if (cb.value === payerName) {
      cb.checked  = true;
      cb.disabled = true;
      card.style.opacity = '0.7';
      card.title  = 'Payer is always included in the split';
    } else {
      cb.disabled = false;
      card.style.opacity = '';
      card.title  = '';
    }
  });
}

// ── BALANCES ──────────────────────────────────────────────────────────────────

async function renderBalances(container) {
  try {
    const [balData, debtEvents, history] = await Promise.all([
      api.get('/api/balances'),
      api.get('/api/debt-events'),
      api.get('/api/settlement-history'),
    ]);

    const { balances, transactions } = balData;
    const maxAbs = balances.length
      ? Math.max(...balances.map(b => Math.abs(b.amount)), 0.01)
      : 1;

    container.innerHTML = `
      <div class="page-header">
        <div>
          <h1 class="page-title">Balances</h1>
          <p class="page-subtitle">
            ${transactions.length === 0
              ? 'All settled up! 🎉'
              : `${transactions.length} outstanding transaction${transactions.length !== 1 ? 's' : ''}`}
          </p>
        </div>
      </div>

      ${balances.length === 0
        ? `<div class="card empty-card">
            <div class="empty-state-lg">
              <div class="empty-icon">⚖️</div>
              <h3>No balances yet</h3>
              <p>Add members and expenses to see balances here.</p>
            </div>
          </div>`
        : `
          <!-- ── Net balance cards ───────────────────────────────────────── -->
          <h2 class="section-title">Net Balances</h2>
          <div class="balances-grid">
            ${balances.map(b => {
              const cls  = balanceClass(b.amount);
              const pct  = Math.min(100, (Math.abs(b.amount) / maxAbs) * 100).toFixed(1);
              const sign = b.amount >= 0 ? '+' : '−';
              return `
                <div class="balance-card balance-${cls}">
                  ${avatar(b.name, 44, 17)}
                  <div class="balance-name">${esc(b.name)}</div>
                  <div class="balance-amount balance-amount-${cls}">
                    ${sign}${fmt$(b.amount)}
                  </div>
                  <div class="balance-status">
                    ${cls === 'positive' ? 'Is owed money'
                      : cls === 'negative' ? 'Owes money'
                      : 'Settled'}
                  </div>
                  <div class="balance-bar">
                    <div class="balance-fill balance-fill-${cls}" style="width:${pct}%"></div>
                  </div>
                </div>
              `;
            }).join('')}
          </div>

          <!-- ── Tab navigation ─────────────────────────────────────────── -->
          <div class="tabs-header">
            <div class="tabs" id="bal-tabs">
              <button class="tab-btn active" data-tab="plan" onclick="switchBalTab(this)">
                📋 Settlement Plan
                ${transactions.length > 0 ? `<span class="tab-count">${transactions.length}</span>` : ''}
              </button>
              <button class="tab-btn" data-tab="events" onclick="switchBalTab(this)">
                🧮 Debt Events
                ${debtEvents.length > 0 ? `<span class="tab-count">${debtEvents.length}</span>` : ''}
              </button>
              <button class="tab-btn" data-tab="history" onclick="switchBalTab(this)">
                🕐 History
                ${history.length > 0 ? `<span class="tab-count tab-count-cleared">${history.length}</span>` : ''}
              </button>
            </div>
          </div>

          <!-- ── Tab 1: Settlement Plan ──────────────────────────────────── -->
          <div id="bal-tab-plan" class="tab-content">
            ${transactions.length > 0
              ? `<p class="section-subtitle">Minimum transactions to settle all outstanding debts</p>
                 <div class="card">
                   <div class="table-container">
                     <table>
                       <thead>
                         <tr><th>Debtor</th><th></th><th>Creditor</th><th>Amount</th><th>Action</th></tr>
                       </thead>
                       <tbody>
                         ${transactions.map(t => `
                           <tr>
                             <td><div class="payer-cell">${avatar(t.from,28,11)}<span>${esc(t.from)}</span></div></td>
                             <td><span class="arrow-cell">owes →</span></td>
                             <td><div class="payer-cell">${avatar(t.to,28,11)}<span>${esc(t.to)}</span></div></td>
                             <td><span class="debt-amount-cell">${fmt$(t.amount)}</span></td>
                             <td>
                               <button class="btn btn-sm btn-success"
                                 onclick="confirmSettle('${esc(t.from)}','${esc(t.to)}',${t.amount})">
                                 ✓ Settle
                               </button>
                             </td>
                           </tr>
                         `).join('')}
                       </tbody>
                     </table>
                   </div>
                 </div>`
              : `<div class="settled-banner">
                   <div class="settled-icon">🎉</div>
                   <h3>All debts are settled!</h3>
                   <p>Everyone is even. Great teamwork!</p>
                 </div>`}
          </div>

          <!-- ── Tab 2: Debt Events (raw per-expense debts) ──────────────── -->
          <div id="bal-tab-events" class="tab-content hidden">
            ${debtEvents.length === 0
              ? `<div class="empty-state-lg">
                   <div class="empty-icon">🧮</div>
                   <h3>No debt events</h3>
                   <p>Add expenses to see individual owing relationships here.</p>
                 </div>`
              : `<p class="section-subtitle">Each person-to-person owing, listed separately per expense — before netting out</p>
                 <div class="card">
                   <div class="table-container">
                     <table>
                       <thead>
                         <tr><th>Owes</th><th></th><th>To</th><th>Amount</th><th>Expense</th><th>Date</th></tr>
                       </thead>
                       <tbody>
                         ${debtEvents.map(e => `
                           <tr>
                             <td><div class="payer-cell">${avatar(e.debtor,28,11)}<span>${esc(e.debtor)}</span></div></td>
                             <td><span class="arrow-cell">owes →</span></td>
                             <td><div class="payer-cell">${avatar(e.creditor,28,11)}<span>${esc(e.creditor)}</span></div></td>
                             <td><span class="debt-amount-cell">${fmt$(e.amount)}</span></td>
                             <td>
                               <div class="event-desc">${esc(e.description)}</div>
                               ${badge(e.category)}
                             </td>
                             <td style="color:var(--text-600);font-size:12.5px">${fmtDate(e.date)}</td>
                           </tr>
                         `).join('')}
                       </tbody>
                     </table>
                   </div>
                 </div>`}
          </div>

          <!-- ── Tab 3: History (all past settlements) ───────────────────── -->
          <div id="bal-tab-history" class="tab-content hidden">
            ${history.length === 0
              ? `<div class="empty-state-lg">
                   <div class="empty-icon">🕐</div>
                   <h3>No settlement history</h3>
                   <p>Each payment you settle will be recorded here permanently.</p>
                 </div>`
              : `<p class="section-subtitle">Every settlement kept as a separate event — newest first</p>
                 <div class="card">
                   <div class="table-container">
                     <table>
                       <thead>
                         <tr><th>Date</th><th>Paid By</th><th></th><th>Paid To</th><th>Amount</th><th>Status</th></tr>
                       </thead>
                       <tbody>
                         ${history.map(h => `
                           <tr>
                             <td style="color:var(--text-600);font-size:12.5px">${fmtDate(h.date)}</td>
                             <td><div class="payer-cell">${avatar(h.from,28,11)}<span>${esc(h.from)}</span></div></td>
                             <td><span class="arrow-cell">paid →</span></td>
                             <td><div class="payer-cell">${avatar(h.to,28,11)}<span>${esc(h.to)}</span></div></td>
                             <td class="amount-cell">${fmt$(h.amount)}</td>
                             <td><span class="badge badge-cleared">✓ Cleared</span></td>
                           </tr>
                         `).join('')}
                       </tbody>
                     </table>
                   </div>
                 </div>`}
          </div>
        `}
    `;
  } catch (err) {
    container.innerHTML = `<div class="error-state">${esc(err.message)}</div>`;
  }
}

/** Switch between Settlement Plan / Debt Events / History tabs */
function switchBalTab(btn) {
  const tab = btn.dataset.tab;
  document.querySelectorAll('#bal-tabs .tab-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  document.querySelectorAll('.tab-content').forEach(el => {
    el.classList.toggle('hidden', el.id !== `bal-tab-${tab}`);
  });
}

function confirmSettle(from, to, amount) {
  openModal(`
    <div class="modal-header">
      <h2 class="modal-title">Confirm Settlement</h2>
      <button class="modal-close" onclick="closeModal()" aria-label="Close">✕</button>
    </div>
    <div class="confirm-body">
      <div class="settle-visual">
        ${avatar(from, 52, 20)}
        <div class="settle-arrow">
          <span class="settle-amount">${fmt$(amount)}</span>
          <span>→</span>
        </div>
        ${avatar(to, 52, 20)}
      </div>
      <p><strong>${esc(from)}</strong> pays <strong>${esc(to)}</strong> <strong>${fmt$(amount)}</strong></p>
      <p class="confirm-note">This payment will be recorded permanently in the History tab with a ✓ Cleared status.</p>
    </div>
    <div class="form-actions">
      <button class="btn btn-ghost" onclick="closeModal()">Cancel</button>
      <button class="btn btn-primary" onclick="doSettle('${esc(from)}','${esc(to)}',${amount})">
        Confirm Settlement
      </button>
    </div>
  `);
}

async function doSettle(from, to, amount) {
  try {
    await api.post('/api/settle', { from_person: from, to_person: to, amount });
    closeModal();
    toast(`Settled! ${from} paid ${to} ${fmt$(amount)}`);
    navigate('balances');
  } catch (err) {
    toast(err.message, 'error');
  }
}




// ── CHARTS ────────────────────────────────────────────────────────────────────

async function renderCharts(container) {
  container.innerHTML = `
    <div class="page-header">
      <div>
        <h1 class="page-title">Charts</h1>
        <p class="page-subtitle">Visual breakdown of your group expenses</p>
      </div>
      <button class="btn btn-ghost" onclick="navigate('charts')">↻ Refresh</button>
    </div>
    <div class="charts-grid">
      <div class="chart-card card" id="chart-paid">
        <div class="card-header">
          <span class="card-title">💸 Paid Per Person</span>
        </div>
        <div class="chart-img-wrap"><div class="spinner"></div></div>
      </div>
      <div class="chart-card card" id="chart-category">
        <div class="card-header">
          <span class="card-title">🏷️ Category Breakdown</span>
        </div>
        <div class="chart-img-wrap"><div class="spinner"></div></div>
      </div>
      <div class="chart-card card" id="chart-balances">
        <div class="card-header">
          <span class="card-title">⚖️ Net Balances</span>
        </div>
        <div class="chart-img-wrap"><div class="spinner"></div></div>
      </div>
    </div>
  `;

  // Load all three charts concurrently
  await Promise.all([
    loadChart('paid',     'chart-paid'),
    loadChart('category', 'chart-category'),
    loadChart('balances', 'chart-balances'),
  ]);
}

async function loadChart(type, cardId) {
  const wrap = document.querySelector(`#${cardId} .chart-img-wrap`);
  if (!wrap) return;
  try {
    const data = await api.get(`/api/charts/${type}`);
    wrap.innerHTML = `<img src="${data.image}" class="chart-img" alt="${type} chart" />`;
  } catch (_) {
    wrap.innerHTML = `<div class="chart-empty">No data to display yet</div>`;
  }
}

// ── XSS Escape Helper ─────────────────────────────────────────────────────────

/** Escape HTML special chars to prevent XSS when inserting user data into innerHTML */
function esc(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

// ── Initialisation ────────────────────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', () => {
  // Close modal when clicking the dark overlay background
  document.getElementById('modal-overlay').addEventListener('click', function (e) {
    if (e.target === this) closeModal();
  });

  // Close modal on Escape key
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') closeModal();
  });

  // Keyboard nav: allow Enter/Space on nav items
  document.querySelectorAll('.nav-item').forEach(el => {
    el.addEventListener('keydown', e => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        navigate(el.dataset.page);
      }
    });
  });

  // Initial render
  navigate('dashboard');
});
