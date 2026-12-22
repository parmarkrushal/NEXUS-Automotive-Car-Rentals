// Light / dark toggle. The change spreads out from the button as a circular wave (View Transitions API).
// Browsers without it get an instant switch with a soft colour fade.
(function () {
  const root = document.documentElement;
  const btn = document.getElementById('themeToggle');
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!btn) return;

  const apply = (theme) => { root.dataset.theme = theme; localStorage.setItem('nexus-theme', theme); };

  // Irregular blot outline around (cx, cy). Same number of points every time, so the browser can morph
  // one shape into the next. Wobble values are fixed so the shape looks like the same ink drop each time.
  const WOB = [0.4, -0.7, 0.9, -0.2, 0.6, -0.9, 0.1, 0.8, -0.5, 0.3, -0.8, 0.7, 0.2, -0.4, 0.95, -0.6,
    0.5, -0.1, -0.9, 0.35, 0.75, -0.3, 0.15, -0.95, 0.65, -0.55, 0.85, -0.25, 0.05, -0.75, 0.45, -0.15,
    0.9, -0.65, 0.25, 0.7, -0.85, 0.55, -0.35, 0.1];
  const blotPath = (cx, cy, rad, seed) => {
    let d = '';
    const n = WOB.length;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2;
      const wob = 1 + 0.2 * Math.sin(3 * a + 0.7 + seed) + 0.12 * Math.sin(7 * a + 1.9) + 0.09 * WOB[(i + seed) % n];
      const rr = rad * wob;
      d += (i ? 'L' : 'M') + (cx + Math.cos(a) * rr).toFixed(1) + ' ' + (cy + Math.sin(a) * rr).toFixed(1) + ' ';
    }
    return d + 'Z';
  };

  // Each fragment: offset from the button (share of the reach), size, start time, seed (edge shape)
  const FRAGS = [
    { ox: 0, oy: 0, size: 1.0, start: 0.00, dur: 0.70, seed: 0 },
    { ox: -0.05, oy: 0.04, size: 0.42, start: 0.06, dur: 0.45, seed: 3 },
    { ox: 0.04, oy: -0.02, size: 0.36, start: 0.12, dur: 0.42, seed: 7 },
    { ox: -0.12, oy: 0.10, size: 0.28, start: 0.20, dur: 0.38, seed: 11 },
    { ox: 0.10, oy: 0.12, size: 0.24, start: 0.27, dur: 0.36, seed: 17 },
    { ox: -0.22, oy: -0.08, size: 0.18, start: 0.34, dur: 0.34, seed: 23 },
  ];
  // One frame of the wave: all fragments as separate closed shapes in one path
  const fragmentsAt = (cx, cy, reach, tt) => {
    let d = '';
    FRAGS.forEach((f) => {
      const p = Math.min(1, Math.max(0, (tt - f.start) / f.dur));
      const grow = 1 - Math.pow(1 - p, 3);
      d += blotPath(cx + f.ox * reach, cy + f.oy * reach, Math.max(0.5, reach * f.size * grow), f.seed);
    });
    return d;
  };
  btn.addEventListener('click', () => {
    const next = root.dataset.theme === 'light' ? 'dark' : 'light';
    if (!document.startViewTransition || reduce) {
      root.classList.add('theme-fade');
      apply(next);
      setTimeout(() => root.classList.remove('theme-fade'), 600);
      return;
    }
    // ink fragments: several drops start at different times, grow and merge into the full cover
    const r = btn.getBoundingClientRect();
    const x = r.left + r.width / 2, y = r.top + r.height / 2;
    const reach = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y)) * 1.12;
    root.classList.add('theme-animating');
    const transition = document.startViewTransition(() => apply(next));
    transition.finished.then(() => root.classList.remove('theme-animating'));
    transition.ready.then(() => {
      const keys = [];
      const steps = 30;
      for (let k = 0; k <= steps; k++) keys.push(`path("${fragmentsAt(x, y, reach, k / steps)}")`);
      try {
        root.animate({ clipPath: keys }, { duration: 1400, easing: 'linear', pseudoElement: '::view-transition-new(root)' });
      } catch (err) {
        root.animate({ clipPath: [`circle(0px at ${x}px ${y}px)`, `circle(${reach}px at ${x}px ${y}px)`] },
          { duration: 900, easing: 'ease-in-out', pseudoElement: '::view-transition-new(root)' });
      }
    });
  });
})();
