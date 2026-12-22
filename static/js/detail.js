// NEXUS model page: angle buttons, colour and wheel options, live estimate.
(function () {
  const root = document.getElementById('model-detail');
  if (!root) return;
  const mv = root.querySelector('model-viewer');
  const base = parseFloat(root.dataset.rate);
  const fmt = (n) => '₹' + Math.round(n).toLocaleString('en-IN');
  let colourAdd = 0, wheelAdd = 0;

  // Paint the car body in the chosen colour. Works on model materials whose name says body/paint/exterior.
  const originals = new WeakMap();
  const tint = (hex) => {
    try {
      if (!mv || !mv.model || !mv.model.materials) return;
      mv.model.materials.forEach((m) => {
        if (!/body|paint|exterior|shell|carpaint/i.test(m.name || '')) return;
        const pbr = m.pbrMetallicRoughness;
        if (!originals.has(m)) originals.set(m, pbr.getBaseColorFactor());
        if (!hex) { pbr.setBaseColorFactor(originals.get(m)); return; }
        const n = parseInt(hex.slice(1), 16);
        pbr.setBaseColorFactor([((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255, 1]);
      });
    } catch (e) { /* model not ready yet: keep the swatch only */ }
  };

  const totalEl = document.getElementById('estimate');
  const colourName = document.getElementById('colour-name');
  const wheelName = document.getElementById('wheel-name');
  const refresh = () => { if (totalEl) totalEl.textContent = fmt(base + colourAdd + wheelAdd); };

  // Colour swatches: tint the label and add the option price
  root.querySelectorAll('.swatch').forEach((btn) => {
    btn.addEventListener('click', () => {
      root.querySelectorAll('.swatch').forEach((b) => b.classList.remove('on'));
      btn.classList.add('on');
      colourAdd = parseFloat(btn.dataset.add) || 0;
      if (colourName) colourName.textContent = btn.dataset.name;
      tint(btn.dataset.name === 'Standard' ? null : btn.dataset.hex);
      refresh();
    });
  });
  // Wheel chips
  root.querySelectorAll('.wheel-chip').forEach((btn) => {
    btn.addEventListener('click', () => {
      root.querySelectorAll('.wheel-chip').forEach((b) => b.classList.remove('on'));
      btn.classList.add('on');
      wheelAdd = parseFloat(btn.dataset.add) || 0;
      if (wheelName) wheelName.textContent = btn.dataset.name;
      refresh();
    });
  });
  // Camera angle buttons use the same smooth orbit animation as the entry
  root.querySelectorAll('.angle-bar button').forEach((btn) => {
    btn.addEventListener('click', () => {
      root.querySelectorAll('.angle-bar button').forEach((b) => b.classList.remove('on'));
      btn.classList.add('on');
      if (mv && window.NexusCine) window.NexusCine.animateOrbit(mv, btn.dataset.orbit, 1100);
    });
  });
  refresh();
})();
