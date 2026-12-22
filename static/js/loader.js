// NEXUS intro: a short wordmark reveal, then the curtain splits open.
// Runs on every full page load. Emits "nexus:ready" when the page may reveal.
(function () {
  const intro = document.getElementById('intro');
  const ready = () => { document.body.classList.add('ready'); window.dispatchEvent(new Event('nexus:ready')); };
  if (!intro) { ready(); return; }

  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce) { intro.remove(); ready(); return; }

  // split the wordmark into letters for the stagger
  const word = intro.querySelector('.intro-word');
  const text = word.textContent;
  word.textContent = '';
  [...text].forEach((ch, i) => {
    const s = document.createElement('span');
    s.className = 'intro-char';
    s.style.setProperty('--i', i);
    s.textContent = ch;
    word.appendChild(s);
  });

  const start = performance.now();
  const MIN_MS = 1200;            // the mark is fully shown after about 1.2 s
  const MAX_MS = 2200;            // never wait longer than this for the page
  let loaded = document.readyState === 'complete';
  window.addEventListener('load', () => { loaded = true; });

  const open = () => {
    intro.classList.add('hide-mark');
    setTimeout(() => intro.classList.add('open'), 200);
    ready();
    setTimeout(() => intro.remove(), 1000);
  };
  const check = (now) => {
    const t = now - start;
    if ((t >= MIN_MS && loaded) || t >= MAX_MS) open();
    else requestAnimationFrame(check);
  };
  requestAnimationFrame(check);
})();
