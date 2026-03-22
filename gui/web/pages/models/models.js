// ─── Page load ────────────────────────────────────────────────────────────
async function onPageLoad() {
  await loadModels();

  document.getElementById('selectAll').addEventListener('change', (e) => {
    const rows = document.querySelectorAll('#modelsTableBody tr');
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
      ? document.querySelectorAll('#modelsTableBody tr').length
      : 0;
    document.getElementById('selectedCount').textContent = selectedRows;
  });
}

// ─── Load models ──────────────────────────────────────────────────────────
async function loadModels() {
  const result = await eel.get_models()();
  if (!result.ok) return;

  const models = result.models;
  const tbody = document.getElementById('modelsTableBody');

  const totalVariants = models.reduce((sum, m) => sum + m.username_variants.length, 0);
  const uniqueTags = new Set(models.flatMap(m => m.tags)).size;

  document.getElementById('statTotal').textContent = models.length;
  document.getElementById('statVariants').textContent = totalVariants;
  document.getElementById('statTags').textContent = uniqueTags;
  document.getElementById('pageCount').textContent = `${models.length} моделей`;

  if (models.length === 0) {
    tbody.innerHTML = `<tr><td colspan="4" style="text-align:center; color:var(--text3); font-family:'JetBrains Mono',monospace; font-size:12px; padding:32px;">Нет моделей</td></tr>`;
    return;
  }

  tbody.innerHTML = models.map(m => `
    <tr data-id="${m.id}" onclick="selectRow(this)">
      <td class="checkbox-cell"><input type="checkbox"></td>
      <td style="font-weight:600;">${m.name}</td>
      <td class="mono">${m.username_variants.length > 0 ? m.username_variants.join(', ') : '—'}</td>
      <td>${m.tags.length > 0 ? m.tags.map(t => `<span class="badge badge-accent">${t}</span>`).join(' ') : '—'}</td>
    </tr>
  `).join('');
}

// ─── Create model ─────────────────────────────────────────────────────────
async function submitCreateModel() {
  const name = document.getElementById('modelName').value.trim();
  if (!name) {
    document.getElementById('modelName').classList.add('error');
    return;
  }

  document.getElementById('modelName').classList.remove('error');
  hideAlert('modelError');

  const usernamesRaw = document.getElementById('modelUsernames').value;
  const tagsRaw = document.getElementById('modelTags').value;

  const username_variants = usernamesRaw.split(',').map(s => s.trim()).filter(Boolean);
  const tags = tagsRaw.split(',').map(s => s.trim()).filter(Boolean);

  const btn = document.getElementById('createModelBtn');
  btn.innerHTML = '<span class="spinner"></span> Создание...';
  btn.disabled = true;

  const result = await eel.create_model(name, username_variants, tags)();

  btn.innerHTML = 'Создать модель';
  btn.disabled = false;

  if (!result.ok) {
    showAlert('modelError', result.error);
    return;
  }

  hideFormView();
  document.getElementById('modelName').value = '';
  document.getElementById('modelUsernames').value = '';
  document.getElementById('modelTags').value = '';
  await loadModels();
}

// ─── Delete models ────────────────────────────────────────────────────────
async function deleteSelected() {
  const selected = document.querySelectorAll('#modelsTableBody tr.selected');
  if (selected.length === 0) return;

  const ids = Array.from(selected).map(row => parseInt(row.dataset.id));
  const result = await eel.delete_models(ids)();

  if (!result.ok) {
    alert(result.error);
    return;
  }

  await loadModels();
  resetSelection();
}
