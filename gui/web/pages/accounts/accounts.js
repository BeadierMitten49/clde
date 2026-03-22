// ─── State ────────────────────────────────────────────────────────────────
let phoneNumberCache = '';
let selectedAccountId = null;

// ─── Page load ────────────────────────────────────────────────────────────
async function onPageLoad() {
  await loadAccounts();

  document.getElementById('tdataInput').addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (!file) return;
    document.getElementById('tdataZone').classList.add('filled');
    document.getElementById('tdataText').classList.add('filled');
    document.getElementById('tdataText').textContent = `✓ ${file.name}`;
  });

  document.getElementById('selectAll').addEventListener('change', (e) => {
    const rows = document.querySelectorAll('#accountsTableBody tr');
    rows.forEach(row => {
      const cb = row.querySelector('input[type="checkbox"]');
      if (!cb) return;
      if (e.target.checked) {
        row.classList.add('selected');
        cb.checked = true;
      } else {
        row.classList.remove('selected');
        cb.checked = false;
      }
    });
    selectedRows = e.target.checked
      ? document.querySelectorAll('#accountsTableBody tr').length
      : 0;
    document.getElementById('selectedCount').textContent = selectedRows;
  });
}

// ─── Load accounts ────────────────────────────────────────────────────────
async function loadAccounts() {
  const result = await eel.get_accounts()();
  if (!result.ok) return;

  const accounts = result.accounts;
  const tbody = document.getElementById('accountsTableBody');

  document.getElementById('statTotal').textContent = accounts.length;
  document.getElementById('statActive').textContent = accounts.filter(a => a.status === 'active').length;
  document.getElementById('statBanned').textContent = accounts.filter(a => a.status === 'banned').length;
  document.getElementById('statCooldown').textContent = accounts.filter(a => a.status === 'cooldown').length;
  document.getElementById('pageCount').textContent = `${accounts.length} записей`;

  if (accounts.length === 0) {
    tbody.innerHTML = `<tr><td colspan="6" style="text-align:center; color:var(--text3); font-family:'JetBrains Mono',monospace; font-size:12px; padding:32px;">Нет аккаунтов</td></tr>`;
    return;
  }

  tbody.innerHTML = accounts.map(a => `
    <tr data-id="${a.id}" data-phone="${a.phone}" onclick="selectRow(this); updateServerSessionBtn(this)">
      <td class="checkbox-cell"><input type="checkbox"></td>
      <td class="mono">${a.phone}</td>
      <td>${statusBadge(a.status)}</td>
      <td class="ch-count">—</td>
      <td class="muted">${a.last_used_at !== 'None' ? a.last_used_at : '—'}</td>
      <td>${(a.badges || []).map(b => `<span class="badge badge-accent">${b.label}</span>`).join(' ')}</td>
    </tr>
  `).join('');
}

// ─── Server session button ────────────────────────────────────────────────
function updateServerSessionBtn(row) {
  const selected = document.querySelectorAll('#accountsTableBody tr.selected');
  const btn = document.getElementById('serverSessionBtn');
  if (selected.length === 1) {
    selectedAccountId = parseInt(selected[0].dataset.id);
    const phone = selected[0].dataset.phone;
    btn.disabled = false;
    document.getElementById('serverSessionAccountName').textContent = `// ${phone}`;
  } else {
    selectedAccountId = null;
    btn.disabled = true;
    document.getElementById('serverSessionAccountName').textContent = '// аккаунт не выбран';
  }
}

// ─── Server session flow ──────────────────────────────────────────────────
async function startServerSession() {
  if (!selectedAccountId) return;

  hideAlert('serverError1');
  const btn = document.getElementById('startServerSessionBtn');
  btn.innerHTML = '<span class="spinner"></span> Создание...';
  btn.disabled = true;

  const result = await eel.start_server_session(selectedAccountId)();

  if (!result.ok) {
    showAlert('serverError1', result.error);
    btn.innerHTML = 'Создать серверную сессию';
    btn.disabled = false;
    return;
  }

  // confirm immediately using authorized client
  const confirmResult = await eel.confirm_server_session(selectedAccountId)();

  btn.innerHTML = 'Создать серверную сессию';
  btn.disabled = false;

  if (!confirmResult.ok) {
    if (confirmResult.error === '2fa_required') {
      document.getElementById('serverStep1').style.display = 'none';
      document.getElementById('serverStep2').style.display = 'block';
    } else {
      showAlert('serverError1', confirmResult.error);
    }
    return;
  }

  hideFormView();
  await loadAccounts();
  resetSelection();
}

async function confirmServerSession2fa() {
  const password = document.getElementById('serverPassword').value.trim();
  if (!password) return;

  hideAlert('serverError2');
  const btn = document.getElementById('confirmServerBtn');
  btn.innerHTML = '<span class="spinner"></span> Вход...';
  btn.disabled = true;

  const result = await eel.confirm_server_session_2fa(selectedAccountId, password)();

  btn.innerHTML = 'Войти';
  btn.disabled = false;

  if (!result.ok) {
    showAlert('serverError2', result.error);
    return;
  }

  document.getElementById('serverStep1').style.display = 'block';
  document.getElementById('serverStep2').style.display = 'none';
  document.getElementById('serverPassword').value = '';
  hideFormView();
  await loadAccounts();
  resetSelection();
}

// ─── Delete accounts ──────────────────────────────────────────────────────
async function deleteSelected() {
  const selected = document.querySelectorAll('#accountsTableBody tr.selected');
  if (selected.length === 0) return;

  const ids = Array.from(selected).map(row => parseInt(row.dataset.id));
  const result = await eel.delete_accounts(ids)();

  if (!result.ok) {
    alert(result.error);
    return;
  }

  await loadAccounts();
  resetSelection();
}

// ─── Phone login flow ─────────────────────────────────────────────────────
async function sendCode() {
  const phone = document.getElementById('phoneNumber').value.trim();
  if (!phone) {
    document.getElementById('phoneNumber').classList.add('error');
    return;
  }

  document.getElementById('phoneNumber').classList.remove('error');
  hideAlert('phoneError1');

  const btn = document.getElementById('sendCodeBtn');
  btn.innerHTML = '<span class="spinner"></span> Отправка...';
  btn.disabled = true;

  const result = await eel.send_code(phone)();

  btn.innerHTML = 'Запросить код';
  btn.disabled = false;

  if (!result.ok) {
    showAlert('phoneError1', result.error);
    return;
  }

  phoneNumberCache = phone;
  document.getElementById('phoneStep1').style.display = 'none';
  document.getElementById('phoneStep2').style.display = 'block';
}

async function confirmCode() {
  const code = document.getElementById('phoneCode').value.trim();
  if (!code) {
    document.getElementById('phoneCode').classList.add('error');
    return;
  }

  document.getElementById('phoneCode').classList.remove('error');
  hideAlert('phoneError2');

  const btn = document.getElementById('confirmCodeBtn');
  btn.innerHTML = '<span class="spinner"></span> Проверка...';
  btn.disabled = true;

  const result = await eel.confirm_code(phoneNumberCache, code)();

  btn.innerHTML = 'Подтвердить';
  btn.disabled = false;

  if (!result.ok) {
    if (result.error === '2fa_required') {
      document.getElementById('phoneStep2').style.display = 'none';
      document.getElementById('phoneStep3').style.display = 'block';
      return;
    }
    showAlert('phoneError2', result.error);
    return;
  }

  await onAccountAdded();
}

async function confirm2fa() {
  const password = document.getElementById('phonePassword').value;
  if (!password) {
    document.getElementById('phonePassword').classList.add('error');
    return;
  }

  document.getElementById('phonePassword').classList.remove('error');
  hideAlert('phoneError3');

  const btn = document.getElementById('confirm2faBtn');
  btn.innerHTML = '<span class="spinner"></span> Вход...';
  btn.disabled = true;

  const result = await eel.confirm_2fa(phoneNumberCache, password)();

  btn.innerHTML = 'Войти';
  btn.disabled = false;

  if (!result.ok) {
    showAlert('phoneError3', result.error);
    return;
  }

  await onAccountAdded();
}

function resetPhoneFlow() {
  document.getElementById('phoneStep1').style.display = 'block';
  document.getElementById('phoneStep2').style.display = 'none';
  document.getElementById('phoneStep3').style.display = 'none';
  document.getElementById('phoneNumber').value = '';
  document.getElementById('phoneCode').value = '';
  phoneNumberCache = '';
  hideAlert('phoneError1');
  hideAlert('phoneError2');
}

// ─── tdata flow ───────────────────────────────────────────────────────────
async function submitTdata() {
  hideAlert('tdataError');
  const btn = document.getElementById('tdataSubmit');
  btn.innerHTML = '<span class="spinner"></span> Добавление...';
  btn.disabled = true;

  setTimeout(async () => {
    btn.innerHTML = 'Добавить аккаунт';
    btn.disabled = false;
    showAlert('tdataError', 'tdata import требует реальной инфраструктуры Telethon');
  }, 800);
}

// ─── After account added ──────────────────────────────────────────────────
async function onAccountAdded() {
  hideFormView();
  resetPhoneFlow();
  await loadAccounts();
}

// ─── Status popup ─────────────────────────────────────────────────────────
function showStatusPopup() {
  if (selectedRows === 0) return;
  const popup = document.getElementById('statusPopup');
  popup.style.display = 'flex';
}

function hideStatusPopup() {
  document.getElementById('statusPopup').style.display = 'none';
}

async function applyStatus(status) {
  hideStatusPopup();
  const selected = document.querySelectorAll('#accountsTableBody tr.selected');
  if (selected.length === 0) return;

  const ids = Array.from(selected).map(row => parseInt(row.dataset.id));
  for (const id of ids) {
    const result = await eel.change_account_status(id, status)();
    if (!result.ok) {
      alert(result.error);
      return;
    }
  }

  await loadAccounts();
  resetSelection();
}
