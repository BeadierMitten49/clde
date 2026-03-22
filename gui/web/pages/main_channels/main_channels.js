let selectedMainChannelId = null;

// ─── Page load ────────────────────────────────────────────────────────────
async function onPageLoad() {
  await loadMainChannels();
  await populateMainSelects();

  document.getElementById('mainMediaInput').addEventListener('change', (e) => {
    const files = e.target.files;
    if (!files.length) return;
    document.getElementById('mainMediaZone').classList.add('filled');
    document.getElementById('mainMediaText').textContent = `✓ ${files.length} файл(ов) выбрано`;
  });

  document.getElementById('selectAllMain').addEventListener('change', (e) => {
    const rows = document.querySelectorAll('#mainChannelsTableBody tr');
    rows.forEach(row => {
      const cb = row.querySelector('input[type="checkbox"]');
      if (!cb) return;
      row.classList.toggle('selected', e.target.checked);
      cb.checked = e.target.checked;
    });
    selectedRows = e.target.checked ? rows.length : 0;
    document.getElementById('selectedCount').textContent = selectedRows;
    updateMainPostButton();
  });
}

// ─── Post button state ────────────────────────────────────────────────────
function updateMainPostButton() {
  const selected = document.querySelectorAll('#mainChannelsTableBody tr.selected');
  const btn = document.getElementById('mainPostBtn');
  if (selected.length === 1) {
    selectedMainChannelId = parseInt(selected[0].dataset.id);
    const username = selected[0].querySelector('td:nth-child(2)').textContent;
    btn.disabled = false;
    document.getElementById('mainPostChannelName').textContent = `// ${username}`;
  } else {
    selectedMainChannelId = null;
    btn.disabled = true;
    document.getElementById('mainPostChannelName').textContent = '// канал не выбран';
  }
}

// ─── Populate selects ─────────────────────────────────────────────────────
async function populateMainSelects() {
  const result = await eel.get_accounts()();
  const accountOptions = result.ok
    ? result.accounts.map(a => `<option value="${a.id}">${a.phone}</option>`).join('')
    : '<option>Ошибка загрузки</option>';

  ['mainCreateAccountId', 'mainExistingAccountId'].forEach(id => {
    document.getElementById(id).innerHTML = accountOptions;
  });
}

// ─── Load main channels ───────────────────────────────────────────────────
async function loadMainChannels() {
  const result = await eel.get_main_channels()();
  if (!result.ok) return;

  const channels = result.channels;
  const tbody = document.getElementById('mainChannelsTableBody');

  document.getElementById('statMainTotal').textContent = channels.length;
  document.getElementById('statMainActive').textContent = channels.filter(c => c.status === 'active').length;
  document.getElementById('statMainBanned').textContent = channels.filter(c => c.status === 'banned').length;
  document.getElementById('statMainStandby').textContent = channels.filter(c => c.status === 'standby').length;
  document.getElementById('pageCount').textContent = `${channels.length} каналов`;

  if (channels.length === 0) {
    tbody.innerHTML = `<tr><td colspan="6" style="text-align:center; color:var(--text3); font-family:'JetBrains Mono',monospace; font-size:12px; padding:32px;">Нет каналов</td></tr>`;
    return;
  }

  tbody.innerHTML = channels.map(c => `
    <tr data-id="${c.id}" onclick="selectRow(this); updateMainPostButton()">
      <td class="checkbox-cell"><input type="checkbox"></td>
      <td class="mono">@${c.username}</td>
      <td class="muted">${c.tg_channel_id}</td>
      <td>${statusBadge(c.status)}</td>
      <td class="muted">${c.account_id ?? '—'}</td>
      <td class="mono" style="font-size:11px;">${c.current_link || '—'}</td>
    </tr>
  `).join('');
}

// ─── Create main channel ──────────────────────────────────────────────────
async function submitCreateMainChannel() {
  const title = document.getElementById('mainCreateTitle').value.trim();
  const username = document.getElementById('mainCreateUsername').value.trim();
  const accountId = parseInt(document.getElementById('mainCreateAccountId').value);

  if (!title || !username) {
    showAlert('mainCreateError', 'Заполните название и username');
    return;
  }

  hideAlert('mainCreateError');

  const btn = document.getElementById('createMainChannelBtn');
  btn.innerHTML = '<span class="spinner"></span> Создание...';
  btn.disabled = true;

  const result = await eel.create_main_channel(accountId, title, username)();

  btn.innerHTML = 'Создать канал';
  btn.disabled = false;

  if (!result.ok) {
    showAlert('mainCreateError', result.error);
    return;
  }

  hideFormView();
  await loadMainChannels();
  resetSelection();
}

// ─── Register existing main channel ──────────────────────────────────────
async function submitRegisterMainChannel() {
  const link = document.getElementById('mainExistingLink').value.trim();
  const accountId = parseInt(document.getElementById('mainExistingAccountId').value);

  if (!link) {
    showAlert('mainExistingError', 'Введите ссылку на канал');
    return;
  }

  hideAlert('mainExistingError');

  const btn = document.getElementById('registerMainChannelBtn');
  btn.innerHTML = '<span class="spinner"></span> Добавление...';
  btn.disabled = true;

  const result = await eel.register_existing_main_channel(link, accountId)();

  btn.innerHTML = 'Добавить канал';
  btn.disabled = false;

  if (!result.ok) {
    showAlert('mainExistingError', result.error);
    return;
  }

  hideFormView();
  await loadMainChannels();
  resetSelection();
}

// ─── Open post form ───────────────────────────────────────────────────────
async function openMainPostForm() {
  showFormView('sendMainPostForm');
  const result = await eel.get_post_defaults()();
  if (result.ok && result.text) {
    document.getElementById('mainPostText').value = result.text;
  }
}

// ─── Send post ────────────────────────────────────────────────────────────
async function submitSendMainPost() {
  if (!selectedMainChannelId) return;

  const text = document.getElementById('mainPostText').value.trim();
  const mediaInput = document.getElementById('mainMediaInput');

  if (!text && !mediaInput.files.length) {
    showAlert('mainPostError', 'Добавьте текст или медиа');
    return;
  }

  hideAlert('mainPostError');

  const btn = document.getElementById('sendMainPostBtn');
  btn.innerHTML = '<span class="spinner"></span> Публикация...';
  btn.disabled = true;

  const mediaBase64 = [];
  for (const file of mediaInput.files) {
    const b64 = await new Promise((resolve) => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result.split(',')[1]);
      reader.readAsDataURL(file);
    });
    mediaBase64.push(b64);
  }

  const result = await eel.send_main_post(selectedMainChannelId, text, mediaBase64.length ? mediaBase64 : null)();

  btn.innerHTML = 'Опубликовать';
  btn.disabled = false;

  if (!result.ok) {
    showAlert('mainPostError', result.error);
    return;
  }

  hideFormView();
  document.getElementById('mainPostText').value = '';
  document.getElementById('mainMediaInput').value = '';
  document.getElementById('mainMediaZone').classList.remove('filled');
  document.getElementById('mainMediaText').textContent = 'Нажмите чтобы выбрать фото/видео или перетащите файлы';
}

// ─── Delete main channels ─────────────────────────────────────────────────
async function deleteSelectedMainChannels() {
  const selected = document.querySelectorAll('#mainChannelsTableBody tr.selected');
  if (selected.length === 0) return;

  const ids = Array.from(selected).map(row => parseInt(row.dataset.id));
  const result = await eel.delete_main_channels(ids)();

  if (!result.ok) {
    alert(result.error);
    return;
  }

  await loadMainChannels();
  resetSelection();
  selectedMainChannelId = null;
  document.getElementById('mainPostBtn').disabled = true;
}
