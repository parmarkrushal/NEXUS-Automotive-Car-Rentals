// NEXUS interactions: nav folding, mobile menu, scroll reveal, counters, booking estimate.
(function () {
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Glass nav folds into a slim pill after the first scroll
  const header = document.querySelector('.site-header');
  const onScroll = () => { if (header) header.classList.toggle('folded', window.scrollY > 60); };
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // Mobile menu
  const menuBtn = document.querySelector('.mobile-menu-btn');
  const menuList = document.querySelector('.nav-links');
  if (menuBtn && menuList) {
    menuBtn.addEventListener('click', () => {
      const open = menuList.classList.toggle('open');
      menuBtn.textContent = open ? 'Close' : 'Menu';
    });
  }

  // Navbar pill: sits exactly on the current page's link. When the page changes it glides
  // from the link of the page you came from to the link of this page. It never follows the cursor.
  const pill = document.getElementById('navPill');
  const links = [...document.querySelectorAll('.nav-link')];
  const KEY = 'nexus-nav-last';
  const fit = (el) => {
    pill.style.left = el.offsetLeft + 'px';
    pill.style.top = el.offsetTop + 'px';
    pill.style.width = el.offsetWidth + 'px';
    pill.style.height = el.offsetHeight + 'px';
    pill.style.opacity = '1';
  };
  const place = (el, instant) => {
    if (!pill || !el) return;
    if (instant) pill.style.transition = 'none';
    fit(el);
    if (instant) { void pill.offsetWidth; pill.style.transition = ''; }
  };
  if (pill && links.length) {
    const current = links.find((a) => a.classList.contains('active'));
    const prevLabel = sessionStorage.getItem(KEY);
    if (current) {
      sessionStorage.setItem(KEY, current.textContent.trim());
      const from = prevLabel && prevLabel !== current.textContent.trim()
        ? links.find((a) => a.textContent.trim() === prevLabel) : null;
      if (from) {
        place(from, true);
        requestAnimationFrame(() => requestAnimationFrame(() => place(current, false)));
      } else {
        place(current, true);
      }
    } else {
      pill.style.opacity = '0';
    }
    // Re-fit the pill whenever the layout changes: window resize, the header shrinking on scroll,
    // or the links list changing size. Otherwise the pill keeps an old position and spills out.
    const refit = () => { if (current) place(current, true); };
    window.addEventListener('resize', refit);
    const header = document.querySelector('.header-inner');
    if (header) {
      header.addEventListener('transitionend', (e) => {
        if (e.propertyName === 'height' || e.propertyName === 'width' || e.propertyName === 'padding') refit();
      });
    }
    const navList = document.querySelector('.nav-links');
    if (navList && 'ResizeObserver' in window) new ResizeObserver(refit).observe(navList);
    refit();
  }

  // Scroll reveal
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { threshold: 0.12 });
  document.querySelectorAll('.reveal, .slide-l, .slide-r').forEach((el) => io.observe(el));

  // Count-up numbers
  document.querySelectorAll('[data-count]').forEach((el) => {
    const target = parseInt(el.dataset.count, 10) || 0;
    if (reduce) { el.textContent = target; return; }
    let i = 0; const steps = 40;
    const timer = setInterval(() => {
      i += 1; el.textContent = Math.round((target * i) / steps);
      if (i >= steps) clearInterval(timer);
    }, 22);
  });

  // Car cards: gentle 3D tilt (tilt-3d.js)
  if (typeof window.init3DTilt === 'function' && !reduce) window.init3DTilt('.car-card-3d-tilt');
})();

// Scroll effects: a progress line at the top, and a slow parallax on the showroom background
(function () {
  const bar = document.getElementById('scrollProgress');
  const ring = document.getElementById('carRing');
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce) return;
  let ticking = false;
  const update = () => {
    const max = document.documentElement.scrollHeight - window.innerHeight;
    if (bar) bar.style.width = (max > 0 ? (window.scrollY / max) * 100 : 0) + '%';
    if (ring) {
      const r = ring.getBoundingClientRect();
      const p = (window.innerHeight - r.top) / (window.innerHeight + r.height);
      ring.style.setProperty('--py', (p * 60 - 30).toFixed(1) + 'px');
    }
    ticking = false;
  };
  window.addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
  update();
})();
