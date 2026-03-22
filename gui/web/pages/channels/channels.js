let selectedChannelId = null;

// ─── Page load ────────────────────────────────────────────────────────────
async function onPageLoad() {
  await loadChannels();
  await populateSelects();

  document.getElementById('photoInput').addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (!file) return;
    document.getElementById('photoZone').classList.add('filled');
    document.getElementById('photoText').textContent = `✓ ${file.name}`;
  });

  document.getElementById('mediaInput').addEventListener('change', (e) => {
    const files = e.target.files;
    if (!files.length) return;
    document.getElementById('mediaZone').classList.add('filled');
    document.getElementById('mediaText').textContent = `✓ ${files.length} файл(ов) выбрано`;
  });

  document.getElementById('selectAllChannels').addEventListener('change', (e) => {
    const rows = document.querySelectorAll('#channelsTableBody tr');
    rows.forEach(row => {
      const cb = row.querySelector('input[type="checkbox"]');
      if (!cb) return;
      row.classList.toggle('selected', e.target.checked);
      cb.checked = e.target.checked;
    });
    selectedRows = e.target.checked ? rows.length : 0;
    document.getElementById('selectedCount').textContent = selectedRows;
    updatePostButton();
  });
}

// ─── Post button state ────────────────────────────────────────────────────
function updatePostButton() {
  const selected = document.querySelectorAll('#channelsTableBody tr.selected');
  const btn = document.getElementById('postBtn');
  const changeBtn = document.getElementById('changeMainChannelBtn');
  if (selected.length === 1) {
    selectedChannelId = parseInt(selected[0].dataset.id);
    const username = selected[0].querySelector('td:nth-child(2)').textContent;
    btn.disabled = false;
    if (changeBtn) changeBtn.disabled = false;
    document.getElementById('postChannelName').textContent = `// ${username}`;
  } else {
    selectedChannelId = null;
    btn.disabled = true;
    if (changeBtn) changeBtn.disabled = true;
    document.getElementById('postChannelName').textContent = '// канал не выбран';
  }
}

// ─── Populate selects ─────────────────────────────────────────────────────
async function populateSelects() {
  const [accountsResult, modelsResult, mainChannelsResult] = await Promise.all([
    eel.get_accounts()(),
    eel.get_models()(),
    eel.get_main_channels()(),
  ]);

  const accountOptions = accountsResult.ok
    ? accountsResult.accounts.map(a => `<option value="${a.id}">${a.phone}</option>`).join('')
    : '<option>Ошибка загрузки</option>';

  const modelOptions = modelsResult.ok
    ? modelsResult.models.map(m => `<option value="${m.id}">${m.name}</option>`).join('')
    : '<option>Ошибка загрузки</option>';

  const mainChannelOptions = '<option value="">— не выбран —</option>' + (mainChannelsResult.ok
    ? mainChannelsResult.channels.map(c => `<option value="${c.id}">@${c.username}</option>`).join('')
    : '');

  ['createAccountId', 'existingAccountId'].forEach(id => {
    document.getElementById(id).innerHTML = accountOptions;
  });
  ['createModelId', 'existingModelId'].forEach(id => {
    document.getElementById(id).innerHTML = modelOptions;
  });
  ['createMainChannelId', 'existingMainChannelId', 'changeMainChannelId'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.innerHTML = mainChannelOptions;
  });

  const applyChannelDefaults = async (modelId) => {
    if (!modelId) return;
    const result = await eel.get_channel_defaults(modelId)();
    if (!result.ok) return;
    document.getElementById('createTitle').value = result.title;
    document.getElementById('createUsername').value = result.username;
  };

  document.getElementById('createModelId').addEventListener('change', (e) => {
    applyChannelDefaults(parseInt(e.target.value));
  });

  // autofill on initial load
  const initialModelId = parseInt(document.getElementById('createModelId').value);
  if (initialModelId) applyChannelDefaults(initialModelId);
}

// ─── Load channels ────────────────────────────────────────────────────────
async function loadChannels() {
  const result = await eel.get_channels()();
  if (!result.ok) return;

  const channels = result.channels;
  const tbody = document.getElementById('channelsTableBody');

  document.getElementById('statChannelsTotal').textContent = channels.length;
  document.getElementById('statChannelsActive').textContent = channels.filter(c => c.status === 'active').length;
  document.getElementById('statChannelsBanned').textContent = channels.filter(c => c.status === 'banned').length;
  document.getElementById('statChannelsShadow').textContent = channels.filter(c => c.status === 'shadow').length;
  document.getElementById('pageCount').textContent = `${channels.length} каналов`;

  if (channels.length === 0) {
    tbody.innerHTML = `<tr><td colspan="7" style="text-align:center; color:var(--text3); font-family:'JetBrains Mono',monospace; font-size:12px; padding:32px;">Нет каналов</td></tr>`;
    return;
  }

  tbody.innerHTML = channels.map(c => `
    <tr data-id="${c.id}" onclick="selectRow(this); updatePostButton()">
      <td class="checkbox-cell"><input type="checkbox"></td>
      <td class="mono">@${c.username}</td>
      <td class="muted">${c.tg_channel_id}</td>
      <td>${statusBadge(c.status)}</td>
      <td class="muted">${c.account_id ?? '—'}</td>
      <td class="muted">${c.model_id ?? '—'}</td>
      <td class="muted">${c.created_at !== 'None' ? c.created_at.slice(0, 10) : '—'}</td>
    </tr>
  `).join('');
}

// ─── Create channel ───────────────────────────────────────────────────────
async function submitCreateChannel() {
  const title = document.getElementById('createTitle').value.trim();
  const username = document.getElementById('createUsername').value.trim();
  const accountId = parseInt(document.getElementById('createAccountId').value);
  const modelId = parseInt(document.getElementById('createModelId').value);
  const photoInput = document.getElementById('photoInput');
  const mainChannelId = document.getElementById('createMainChannelId').value;

  if (!title || !username) {
    showAlert('createError', 'Заполните название и username');
    return;
  }

  hideAlert('createError');

  const btn = document.getElementById('createChannelBtn');
  btn.innerHTML = '<span class="spinner"></span> Создание...';
  btn.disabled = true;

  let photoBase64 = null;
  if (photoInput.files[0]) {
    photoBase64 = await new Promise((resolve) => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result.split(',')[1]);
      reader.readAsDataURL(photoInput.files[0]);
    });
  }

  const result = await eel.create_channel(accountId, modelId, title, username, photoBase64, mainChannelId ? parseInt(mainChannelId) : null)();

  btn.innerHTML = 'Создать канал';
  btn.disabled = false;

  if (!result.ok) {
    showAlert('createError', result.error);
    return;
  }

  hideFormView();
  await loadChannels();
  resetSelection();
}

// ─── Register existing channel ────────────────────────────────────────────
async function submitRegisterChannel() {
  const link = document.getElementById('existingLink').value.trim();
  const accountId = parseInt(document.getElementById('existingAccountId').value);
  const modelId = parseInt(document.getElementById('existingModelId').value);
  const mainChannelId = document.getElementById('existingMainChannelId').value;

  if (!link) {
    showAlert('existingError', 'Введите ссылку на канал');
    return;
  }

  hideAlert('existingError');

  const btn = document.getElementById('registerChannelBtn');
  btn.innerHTML = '<span class="spinner"></span> Добавление...';
  btn.disabled = true;

  const result = await eel.register_existing_channel(link, accountId, modelId, mainChannelId ? parseInt(mainChannelId) : null)();

  btn.innerHTML = 'Добавить канал';
  btn.disabled = false;

  if (!result.ok) {
    showAlert('existingError', result.error);
    return;
  }

  hideFormView();
  await loadChannels();
  resetSelection();
}

// ─── Open post form ───────────────────────────────────────────────────────
async function openPostForm() {
  showFormView('sendPostForm');
  const result = await eel.get_post_defaults()();
  if (result.ok && result.text) {
    document.getElementById('postText').value = result.text;
  }
}

// ─── Send post ────────────────────────────────────────────────────────────
async function submitSendPost() {
  if (!selectedChannelId) return;

  const text = document.getElementById('postText').value.trim();
  const mediaInput = document.getElementById('mediaInput');

  if (!text && !mediaInput.files.length) {
    showAlert('postError', 'Добавьте текст или медиа');
    return;
  }

  hideAlert('postError');

  const btn = document.getElementById('sendPostBtn');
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

  const result = await eel.send_post(selectedChannelId, text, mediaBase64.length ? mediaBase64 : null)();

  btn.innerHTML = 'Опубликовать';
  btn.disabled = false;

  if (!result.ok) {
    showAlert('postError', result.error);
    return;
  }

  hideFormView();
  document.getElementById('postText').value = '';
  document.getElementById('mediaInput').value = '';
  document.getElementById('mediaZone').classList.remove('filled');
  document.getElementById('mediaText').textContent = 'Нажмите чтобы выбрать фото/видео или перетащите файлы';
}

// ─── Delete channels ──────────────────────────────────────────────────────
async function deleteSelectedChannels() {
  const selected = document.querySelectorAll('#channelsTableBody tr.selected');
  if (selected.length === 0) return;

  const ids = Array.from(selected).map(row => parseInt(row.dataset.id));
  const result = await eel.delete_channels(ids)();

  if (!result.ok) {
    alert(result.error);
    return;
  }

  await loadChannels();
  resetSelection();
  selectedChannelId = null;
  document.getElementById('postBtn').disabled = true;
}
