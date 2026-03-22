async function onPageLoad() {
  await loadSettings();
}

async function loadSettings() {
  const result = await eel.get_settings()();
  if (!result.ok) return;

  document.getElementById('apiId').value = result.telegram.api_id;
  document.getElementById('apiHash').value = result.telegram.api_hash;
  document.getElementById('titleTemplate').value = result.channel_templates.title_template;
  document.getElementById('usernameTemplate').value = result.channel_templates.username_template;
  document.getElementById('postTextTemplate').value = result.post_templates.text_template;
}

function switchSettingsTab(tabEl, targetId) {
  tabEl.closest('.form-tabs').querySelectorAll('.form-tab').forEach(t => t.classList.remove('active'));
  document.querySelectorAll('.form-tab-content').forEach(c => c.classList.remove('active'));
  tabEl.classList.add('active');
  document.getElementById(targetId).classList.add('active');
}

async function submitSaveSettings() {
  const apiId = document.getElementById('apiId').value.trim();
  const apiHash = document.getElementById('apiHash').value.trim();
  const titleTemplate = document.getElementById('titleTemplate').value.trim();
  const usernameTemplate = document.getElementById('usernameTemplate').value.trim();
  const postTextTemplate = document.getElementById('postTextTemplate').value.trim();

  if (!titleTemplate || !usernameTemplate) {
    showAlert('settingsError', 'Шаблоны названия и username не могут быть пустыми');
    return;
  }

  hideAlert('settingsError');
  hideAlert('settingsSuccess');

  const btn = document.getElementById('saveSettingsBtn');
  btn.innerHTML = '<span class="spinner"></span> Сохранение...';
  btn.disabled = true;

  const result = await eel.save_settings(apiId, apiHash, titleTemplate, usernameTemplate, postTextTemplate)();

  btn.innerHTML = 'Сохранить';
  btn.disabled = false;

  if (!result.ok) {
    showAlert('settingsError', result.error);
    return;
  }

  showAlert('settingsSuccess', 'Настройки сохранены');
}
