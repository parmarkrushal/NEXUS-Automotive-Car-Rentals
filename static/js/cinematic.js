// NEXUS cinematic controller
// 1. Splits headlines into letters for the entry animation.
// 2. Plays a camera sweep into each model on load (entry).
// 3. Drives the camera orbit from scroll position through CINE_KEYS (chapters).
// 4. Exposes animateOrbit() for the angle buttons and configurator.
(function () {
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const ease = (t) => 1 - Math.pow(1 - t, 3);

  // Parse "theta phi radius" strings like "-35deg 78deg 100%"
  const parseOrbit = (str) => {
    const m = String(str).match(/(-?[\d.]+)deg\s+(-?[\d.]+)deg\s+(-?[\d.]+)%/);
    return m ? [parseFloat(m[1]), parseFloat(m[2]), parseFloat(m[3])] : [0, 78, 100];
  };
  const fmt = ([t, p, r]) => `${t.toFixed(1)}deg ${p.toFixed(1)}deg ${r.toFixed(1)}%`;

  // Smoothly move a model-viewer camera from its current orbit to a target
  function animateOrbit(mv, target, ms = 1400) {
    const from = parseOrbit(mv.cameraOrbit);
    const start = performance.now();
    const to = typeof target === 'string' ? parseOrbit(target) : target;
    const step = (now) => {
      const t = Math.min(1, (now - start) / ms);
      const e = ease(t);
      const cur = [0, 1, 2].map((i) => from[i] + (to[i] - from[i]) * e);
      mv.cameraOrbit = fmt(cur);
      if (t < 1) requestAnimationFrame(step);
    };
    if (reduce) { mv.cameraOrbit = fmt(to); return; }
    requestAnimationFrame(step);
  }
  window.NexusCine = { animateOrbit, parseOrbit, fmt };

  // 1. Split headlines into letters (keeps words together)
  document.querySelectorAll('[data-split]').forEach((el) => {
    const text = el.textContent.trim();
    el.textContent = '';
    let i = 0;
    text.split(' ').forEach((word, wi, arr) => {
      const w = document.createElement('span');
      w.className = 'split-word';
      [...word].forEach((ch) => {
        const c = document.createElement('span');
        c.className = 'split-char';
        c.style.setProperty('--i', i++);
        c.textContent = ch;
        w.appendChild(c);
      });
      el.appendChild(w);
      if (wi < arr.length - 1) el.appendChild(document.createTextNode(' '));
    });
  });

  // 2 & 3. Each chapter has one model-viewer
  const chapters = [...document.querySelectorAll('[data-chapter]')];
  const keys = (window.NEXUS_CINE_KEYS || []).map((k) => [k[0], k[1], k[2]]);

  // Interpolate scroll progress 0..1 across the keyframes
  const orbitAt = (p) => {
    if (keys.length < 2) return keys[0] || [-35, 78, 100];
    const seg = p * (keys.length - 1);
    const i = Math.min(keys.length - 2, Math.floor(seg));
    const t = seg - i;
    const a = keys[i], b = keys[i + 1];
    return [0, 1, 2].map((k) => a[k] + (b[k] - a[k]) * t);
  };

  chapters.forEach((ch) => {
    const stage = ch.querySelector('.stage');
    const mv = ch.querySelector('model-viewer');
    const bar = ch.querySelector('.progress-line');
    if (!stage || !mv) return;

    // Entry: once the model is loaded, sweep in from the side and settle on the first keyframe
    const entry = () => {
      if (reduce || ch.dataset.entry !== 'true') { stage.classList.add('entered'); return; }
      // camera starts at the side (a door-like angle, far away) and glides to the front 3/4 view
      mv.cameraOrbit = '-95deg 82deg 150%';
      setTimeout(() => animateOrbit(mv, fmt(orbitAt(0)), 2800), 150);
      // the text starts together with the camera move (the model's entry)
      stage.classList.add('entered');
    };
    // Start the entry only after the loader has lifted
    const whenReady = (fn) => (document.body.classList.contains('ready') ? fn() : window.addEventListener('nexus:ready', fn, { once: true }));
    const startEntry = () => whenReady(() => (mv.loaded ? entry() : mv.addEventListener('load', entry, { once: true })));
    startEntry();
    // Safety net: if the 3D model is slow or blocked, still show the text after a short wait
    setTimeout(() => stage.classList.add('entered'), 6000);
    // Non-entry chapters just reveal their UI when they come on screen
    if (ch.dataset.entry !== 'true') {
      const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { stage.classList.add('entered'); io.disconnect(); } }), { threshold: 0.2 });
      io.observe(stage);
    }

    // Free chapters (model page) keep the user's own camera: only the entry runs
    if (ch.dataset.free === 'true') return;

    // Scroll-driven camera
    const update = () => {
      const rect = ch.getBoundingClientRect();
      const range = ch.offsetHeight - window.innerHeight;
      const p = Math.min(1, Math.max(0, -rect.top / range));
      if (bar) bar.style.width = (p * 100) + '%';
      if (!reduce) mv.cameraOrbit = fmt(orbitAt(p));
    };
    if (!reduce) window.addEventListener('scroll', () => requestAnimationFrame(update), { passive: true });
    update();
  });

  // Hero intro text fades in on page load even without a model
  if (chapters.length === 0) document.querySelectorAll('.stage').forEach((s) => s.classList.add('entered'));
})();
