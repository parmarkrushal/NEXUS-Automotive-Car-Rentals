// Crossover headline: the photo sits behind the headline. The dark letters stay dark,
// and a white copy is clipped to the exact area of the photo, so the colour changes
// wherever the photo slides under the letters. Original code for NEXUS.
(function () {
  const section = document.querySelector('[data-xover]');
  if (!section) return;
  const photo = section.querySelector('.xo-photo');
  const top = section.querySelector('.xo-top');
  const stack = section.querySelector('.xo-stack');
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!photo || !top || !stack) return;

  function update() {
    const range = section.offsetHeight - window.innerHeight;
    const p = Math.min(1, Math.max(0, -section.getBoundingClientRect().top / range));
    // The photo drifts up as you scroll, so the cut line moves through the letters
    const drift = (0.5 - p) * 18; // vh
    photo.style.transform = `translate(-50%, calc(-50% + ${drift}vh))`;

    const pr = photo.getBoundingClientRect();
    const sr = stack.getBoundingClientRect();
    const t = Math.max(0, pr.top - sr.top);
    const r = Math.max(0, sr.right - pr.right);
    const b = Math.max(0, sr.bottom - pr.bottom);
    const l = Math.max(0, pr.left - sr.left);
    top.style.clipPath = `inset(${t}px ${r}px ${b}px ${l}px)`;
  }

  if (reduce) { update(); return; }
  window.addEventListener('scroll', () => requestAnimationFrame(update), { passive: true });
  window.addEventListener('resize', update);
  update();
})();
