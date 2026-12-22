// Command palette: Ctrl+K (Cmd+K on Mac) opens it. Type to filter pages, cars and actions. Enter opens.
(function () {
  const box = document.getElementById('palette');
  const input = document.getElementById('paletteInput');
  const list = document.getElementById('paletteList');
  const items = window.NEXUS_PALETTE || [];
  if (!box || !input || !list) return;
  let shown = [], active = 0;

  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  const render = () => {
    const q = input.value.trim().toLowerCase();
    shown = items.filter((i) => !q || (i.label + ' ' + (i.hint || '') + ' ' + i.group).toLowerCase().includes(q));
    active = Math.min(active, Math.max(0, shown.length - 1));
    if (!shown.length) { list.innerHTML = '<li class="palette-empty">Nothing found</li>'; return; }
    let last = '';
    list.innerHTML = shown.map((i, n) => {
      const head = i.group !== last ? `<li class="palette-group">${esc(i.group)}</li>` : '';
      last = i.group;
      return head + `<li class="palette-item ${n === active ? 'on' : ''}" role="option" data-n="${n}">
        <span>${esc(i.label)}</span><small>${esc(i.hint || '')}</small></li>`;
    }).join('');
    const on = list.querySelector('.on');
    if (on) on.scrollIntoView({ block: 'nearest' });
  };

  const open = () => { box.hidden = false; input.value = ''; active = 0; render(); setTimeout(() => input.focus(), 10); };
  const close = () => { box.hidden = true; };
  const go = (n) => { const it = shown[n]; if (it) window.location.href = it.url; };

  document.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); box.hidden ? open() : close(); return; }
    if (box.hidden) return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowDown') { e.preventDefault(); active = Math.min(active + 1, shown.length - 1); render(); }
    if (e.key === 'ArrowUp') { e.preventDefault(); active = Math.max(active - 1, 0); render(); }
    if (e.key === 'Enter') { e.preventDefault(); go(active); }
  });
  input.addEventListener('input', () => { active = 0; render(); });
  list.addEventListener('click', (e) => { const li = e.target.closest('.palette-item'); if (li) go(Number(li.dataset.n)); });
  box.addEventListener('click', (e) => { if (e.target === box) close(); });
})();
