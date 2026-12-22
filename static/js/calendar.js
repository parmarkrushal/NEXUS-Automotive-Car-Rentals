// Booking calendar: one month grid. Booked days and past days are disabled. Pick a start day, then an end day.
// The chosen dates go into the hidden start/end fields, so the form posts exactly as before.
(function () {
  const form = document.getElementById('bookForm');
  const grid = document.getElementById('calGrid');
  if (!form || !grid) return;
  const startIn = document.getElementById('startInput');
  const endIn = document.getElementById('endInput');
  const title = document.getElementById('calTitle');
  const hint = document.getElementById('calHint');
  const rate = parseFloat(form.dataset.rate) || 0;
  const busy = window.NEXUS_BUSY || [];
  const today = new Date(window.NEXUS_TODAY + 'T00:00:00');
  const iso = (d) => d.toISOString().slice(0, 10);
  const parse = (s) => new Date(s + 'T00:00:00');
  const money = (n) => '₹' + Math.round(n).toLocaleString('en-IN');

  let view = new Date(today.getFullYear(), today.getMonth(), 1);
  let start = null, end = null;

  const isBusy = (d) => busy.some(([s, e]) => d >= parse(s) && d <= parse(e));
  // true if any booked day lies between two dates (a range cannot jump over a booking)
  const crossesBusy = (a, b) => busy.some(([s, e]) => parse(s) > a && parse(e) < b);

  const fmt = (d) => d.toLocaleDateString('en-GB', { day: '2-digit', month: 'short' });
  const updateBreakdown = () => {
    const days = start && end ? Math.round((end - start) / 86400000) + 1 : 0;
    document.getElementById('breakDays').textContent = days ? `${days} day${days > 1 ? 's' : ''} × ${money(rate)}` : 'Days';
    document.getElementById('breakSub').textContent = days ? `${fmt(start)} → ${fmt(end)}` : '-';
    const total = days ? money(days * rate) : '-';
    document.getElementById('total').textContent = total;
    document.getElementById('stickyTotal').textContent = total;
  };
  const setHint = (text) => { if (hint) hint.textContent = text; };

  const render = () => {
    title.textContent = view.toLocaleDateString('en-GB', { month: 'long', year: 'numeric' });
    grid.innerHTML = '';
    const first = (view.getDay() + 6) % 7;            // Monday-first
    for (let i = 0; i < first; i++) grid.appendChild(document.createElement('span'));
    const days = new Date(view.getFullYear(), view.getMonth() + 1, 0).getDate();
    for (let n = 1; n <= days; n++) {
      const d = new Date(view.getFullYear(), view.getMonth(), n);
      const b = document.createElement('button');
      b.type = 'button';
      b.textContent = n;
      b.className = 'cal-day';
      const past = d < today;
      const booked = isBusy(d);
      if (past || booked) { b.disabled = true; b.classList.add(booked ? 'is-busy' : 'is-past'); }
      if (start && +d === +start) b.classList.add('is-start');
      if (end && +d === +end) b.classList.add('is-end');
      if (start && end && d > start && d < end) b.classList.add('in-range');
      b.addEventListener('click', () => pick(d));
      grid.appendChild(b);
    }
  };

  const pick = (d) => {
    if (!start || (start && end)) {
      start = d; end = null;
      setHint('Now pick the return date.');
    } else if (d < start) {
      start = d; setHint('Now pick the return date.');
    } else if (crossesBusy(start, d)) {
      start = d; end = null;
      setHint('That range has a booked day in it. Start again from here.');
    } else {
      end = d; setHint(`${fmt(start)} to ${fmt(end)} selected.`);
    }
    startIn.value = start ? iso(start) : '';
    endIn.value = end ? iso(end) : '';
    startIn.dispatchEvent(new Event('change'));
    endIn.dispatchEvent(new Event('change'));
    updateBreakdown();
    render();
  };

  document.getElementById('calPrev').addEventListener('click', () => {
    const prev = new Date(view.getFullYear(), view.getMonth() - 1, 1);
    if (prev >= new Date(today.getFullYear(), today.getMonth(), 1)) { view = prev; render(); }
  });
  document.getElementById('calNext').addEventListener('click', () => { view = new Date(view.getFullYear(), view.getMonth() + 1, 1); render(); });

  form.addEventListener('submit', (e) => {
    if (!startIn.value || !endIn.value) {
      e.preventDefault();
      setHint('Please choose a pick-up and a return date first.');
      document.getElementById('cal').scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
  });

  render();
  updateBreakdown();
})();
