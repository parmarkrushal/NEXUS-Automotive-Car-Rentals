// NEXUS car ring: every car stands on one ring. The front one is selected and sets the section colour.
// Click a car at the back, use the arrows, or the tabs. Original code for NEXUS.
(function () {
  const root = document.getElementById('carRing');
  const cars = window.NEXUS_RING || [];
  if (!root || !cars.length) return;

  const orbit = document.getElementById('ringOrbit');
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const N = cars.length;
  const STEP = 360 / N;
  const pad = (n) => String(n).padStart(2, '0');
  const luminance = (hex) => {
    const n = parseInt(hex.slice(1), 16);
    return (0.2126 * ((n >> 16) & 255) + 0.7152 * ((n >> 8) & 255) + 0.0722 * (n & 255)) / 255;
  };
  let idx = 0, pos = 0, busy = false;

  // one image per car, placed on the ring
  const items = cars.map((c, j) => {
    const el = document.createElement('div');
    el.className = 'ring-item';
    const img = document.createElement('img');
    img.src = c.img;
    img.alt = c.name + ' (' + c.brand + ')';
    img.draggable = false;
    img.decoding = 'async';
    el.appendChild(img);
    el.addEventListener('click', () => { if (j !== idx) { go(j); restart(); } });
    orbit.appendChild(el);
    return el;
  });

  // tabs and counter
  const tabs = document.getElementById('ringTabs');
  cars.forEach((c, j) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.textContent = c.name;
    b.addEventListener('click', () => { go(j); restart(); });
    tabs.appendChild(b);
  });
  document.getElementById('ringAll').textContent = pad(N);

  const paint = (i) => {
    const c = cars[i];
    root.style.setProperty('--ring-a', c.tone[0]);
    // text and buttons always contrast with the background, whatever colour the car is
    const light = luminance(c.tone[0]) > 0.6;
    root.style.setProperty('--ring-ink', light ? '#111114' : '#ffffff');
    root.style.setProperty('--ring-inv', light ? '#ffffff' : '#111114');
    root.style.setProperty('--ring-b', c.tone[1]);
    document.getElementById('ringBrand').textContent = c.brand;
    document.getElementById('ringName').textContent = c.name;
    document.getElementById('ringPrice').textContent = '₹' + Math.round(c.rate).toLocaleString('en-IN') + ' / day';
    document.getElementById('ringCfg').href = c.cfg_url;
    document.getElementById('ringBook').href = c.book_url;
    document.getElementById('ringEngine').textContent = c.engine + ' · ' + c.engine_sub;
    document.getElementById('ringPower').textContent = c.power;
    document.getElementById('ringSpeed').textContent = c.speed;
    document.getElementById('ringAccel').textContent = c.accel;
    document.getElementById('ringNow').textContent = pad(i + 1);
    [...tabs.children].forEach((t, j) => t.setAttribute('aria-selected', j === i));
  };

  // place every car on the ring for the current position (in "cars")
  const place = () => {
    const w = orbit.clientWidth, h = orbit.clientHeight;
    const radius = w * (window.innerWidth <= 900 ? 0.36 : 0.48);
    items.forEach((el, j) => {
      let a = ((j - pos) * -STEP) % 360;
      if (a > 180) a -= 360;
      if (a < -180) a += 360;
      const r = (a * Math.PI) / 180;
      const z = (Math.cos(r) + 1) / 2;          // 1 at the front, 0 at the back
      const scale = 0.5 + 0.5 * Math.pow(z, 2.5);
      const x = Math.sin(r) * radius;
      const y = (1 - z) * h * 0.16;
      el.style.transform = `translate(${x.toFixed(1)}px, calc(-50% + ${y.toFixed(1)}px)) scale(${scale.toFixed(3)})`;
      el.style.zIndex = String(Math.round(z * 100));
      el.style.opacity = Math.min(1, Math.max(0, (z - 0.1) * 2.6)).toFixed(3);
      // the car in front is sharp; the cars behind it are blurred
      // front = this car is within half a step of the front, measured around the full ring (works after any number of turns)
      const d = (((j - pos) % N) + N) % N;
      const front = d < 0.5 || d > N - 0.5;
      el.style.filter = front ? 'none' : `blur(${Math.min(8, (1 - z) * 8 + 2)}px)`;
      el.style.cursor = z > 0.9 ? 'default' : 'pointer';
    });
  };

  const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  const go = (i, dir) => {
    i = ((i % N) + N) % N;
    if (i === idx || busy) return;
    let delta = dir
      ? dir * ((((dir > 0 ? i - idx : idx - i) % N) + N) % N)
      : ((i - idx + N + Math.floor(N / 2)) % N) - Math.floor(N / 2);
    if (!delta) delta = i - idx;
    const from = pos, to = pos + delta;
    idx = i;
    paint(i);
    if (reduce) { pos = to; place(); return; }
    busy = true;
    const t0 = performance.now(), dur = 900 + 150 * (Math.abs(delta) - 1);
    const frame = (t) => {
      const k = Math.min(1, (t - t0) / dur);
      pos = from + (to - from) * ease(k);
      place();
      if (k < 1) requestAnimationFrame(frame);
      else busy = false;
    };
    requestAnimationFrame(frame);
  };

  // auto-advance every 6 s while the section is on screen
  let timer = 0;
  const restart = () => {
    clearTimeout(timer);
    if (reduce) return;
    timer = setTimeout(() => { go(idx + 1, 1); restart(); }, 6000);
  };
  document.getElementById('ringNext').addEventListener('click', () => { go(idx + 1, 1); restart(); });
  document.getElementById('ringPrev').addEventListener('click', () => { go(idx - 1, -1); restart(); });
  root.addEventListener('pointerenter', () => clearTimeout(timer));
  root.addEventListener('pointerleave', restart);
  new ResizeObserver(place).observe(orbit);

  paint(0);
  place();
  restart();
})();
