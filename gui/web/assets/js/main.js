// ─── State ────────────────────────────────────────────────────────────────
let currentPage = 'accounts';
let selectedRows = 0;
const sortState = {};
const pageScriptsLoaded = {};
const pageOnLoad = {};

const pageTitles = {
  accounts: 'Аккаунты',
  main_channels: 'Основные каналы',
  channels: 'Каналы',
  models: 'Модели',
  stats: 'Статистика',
  settings: 'Настройки',
};

const pageCounts = {
  accounts: '0 записей',
  main_channels: '0 каналов',
  channels: '0 каналов',
  models: '0 моделей',
  stats: '0 каналов',
  settings: '',
};

// ─── Navigation ───────────────────────────────────────────────────────────
async function switchPage(page, navEl) {
  currentPage = page;

  document.querySelectorAll('.nav-item').forEach(el => el.classList.remove('active'));
  navEl.classList.add('active');

  document.getElementById('pageTitle').textContent = pageTitles[page];
  document.getElementById('pageCount').textContent = pageCounts[page];

  const container = document.getElementById('pageContainer');
  container.innerHTML = '';
  container.classList.remove('page-enter');
  void container.offsetWidth;
  container.classList.add('page-enter');

  const res = await fetch(`pages/${page}/${page}.html`);
  container.innerHTML = await res.text();

  resetSelection();

  if (!pageScriptsLoaded[page]) {
    await new Promise((resolve) => {
      const script = document.createElement('script');
      script.src = `pages/${page}/${page}.js`;
      script.onload = resolve;
      document.head.appendChild(script);
    });
    pageScriptsLoaded[page] = true;
    // Store the onPageLoad function after first load
    if (typeof onPageLoad === 'function') {
      pageOnLoad[page] = onPageLoad;
    }
  }

  if (typeof pageOnLoad[page] === 'function') {
    pageOnLoad[page]();
  }
}

// ─── Selection ────────────────────────────────────────────────────────────
function resetSelection() {
  selectedRows = 0;
  const el = document.getElementById('selectedCount');
  if (el) el.textContent = '0';
}

function selectRow(row) {
  const wasSelected = row.classList.contains('selected');
  const checkbox = row.querySelector('input[type="checkbox"]');

  if (wasSelected) {
    row.classList.remove('selected');
    if (checkbox) checkbox.checked = false;
    selectedRows = Math.max(0, selectedRows - 1);
  } else {
    row.classList.add('selected');
    if (checkbox) checkbox.checked = true;
    selectedRows++;
  }

  const el = document.getElementById('selectedCount');
  if (el) el.textContent = selectedRows;
}

// ─── Form helpers ─────────────────────────────────────────────────────────
function showFormView(id) {
  document.querySelectorAll('.form-view').forEach(el => {
    el.style.display = 'none';
    el.classList.remove('visible');
  });
  const el = document.getElementById(id);
  if (el) { el.style.display = 'block'; el.classList.add('visible'); }
}

function hideFormView() {
  document.querySelectorAll('.form-view').forEach(el => {
    el.style.display = 'none';
    el.classList.remove('visible');
  });
}

function switchFormTab(tabEl, targetId) {
  const form = tabEl.closest('.form-view');
  form.querySelectorAll('.form-tab').forEach(t => t.classList.remove('active'));
  form.querySelectorAll('.form-tab-content').forEach(c => c.classList.remove('active'));
  tabEl.classList.add('active');
  document.getElementById(targetId).classList.add('active');
}

function showAlert(id, message) {
  const el = document.getElementById(id);
  if (!el) return;
  el.textContent = message;
  el.classList.add('visible');
}

function hideAlert(id) {
  const el = document.getElementById(id);
  if (el) el.classList.remove('visible');
}

// ─── Table sorting ────────────────────────────────────────────────────────
function sortTable(tableId, colIndex) {
  const table = document.getElementById(tableId);
  if (!table) return;

  const tbody = table.querySelector('tbody');
  const rows = Array.from(tbody.querySelectorAll('tr'));

  const prev = sortState[tableId];
  let dir = 'asc';
  if (prev && prev.col === colIndex && prev.dir === 'asc') dir = 'desc';
  sortState[tableId] = { col: colIndex, dir };

  table.querySelectorAll('th').forEach((th, i) => {
    th.classList.remove('sort-asc', 'sort-desc');
    if (i === colIndex) th.classList.add(dir === 'asc' ? 'sort-asc' : 'sort-desc');
  });

  rows.sort((a, b) => {
    const aText = (a.cells[colIndex]?.textContent || '').trim();
    const bText = (b.cells[colIndex]?.textContent || '').trim();
    const aNum = parseFloat(aText);
    const bNum = parseFloat(bText);
    const cmp = (!isNaN(aNum) && !isNaN(bNum))
      ? aNum - bNum
      : aText.localeCompare(bText, 'ru');
    return dir === 'asc' ? cmp : -cmp;
  });

  rows.forEach(row => tbody.appendChild(row));
}

// ─── Badge helper ─────────────────────────────────────────────────────────
function statusBadge(status) {
  const map = {
    active:   ['badge-green', 'active'],
    banned:   ['badge-red',   'banned'],
    cooldown: ['badge-yellow','cooldown'],
    standby:  ['badge-accent','standby'],
    shadow:   ['badge-yellow','shadow'],
  };
  const [cls, label] = map[status] || ['badge-accent', status];
  return `<span class="badge ${cls}"><span class="badge-dot"></span>${label}</span>`;
}

// ─── Init ─────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  const firstNav = document.querySelector('.nav-item');
  if (!firstNav) return;

  const tryLoad = () => {
    if (typeof eel !== 'undefined' && eel._websocket && eel._websocket.readyState === WebSocket.OPEN) {
      switchPage('accounts', firstNav);
    } else {
      setTimeout(tryLoad, 50);
    }
  };
  tryLoad();
});
