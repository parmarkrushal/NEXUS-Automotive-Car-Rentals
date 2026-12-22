// Booking page gallery: thumbnails switch the main photo, hover zooms, and "3D" turns to the model.
(function () {
  const main = document.getElementById('mainView');
  if (!main) return;
  const img = document.getElementById('mainImg');
  const zoom = document.getElementById('zoomBox');
  const view3d = document.getElementById('view3d');
  const thumbs = [...document.querySelectorAll('.thumb')];

  const show = (btn) => {
    thumbs.forEach((t) => t.classList.toggle('on', t === btn));
    const is3d = btn.dataset.view === '3d';
    if (view3d) view3d.hidden = !is3d;
    if (zoom) zoom.hidden = is3d;
    if (!is3d && img) img.src = btn.dataset.src;
  };
  thumbs.forEach((t) => t.addEventListener('click', () => show(t)));
  thumbs.forEach((t) => t.addEventListener('mouseenter', () => { if (t.dataset.src) show(t); }));

  // Amazon-style zoom: the image is magnified around the pointer
  if (zoom && img) {
    zoom.addEventListener('mousemove', (e) => {
      const r = zoom.getBoundingClientRect();
      img.style.transformOrigin = `${((e.clientX - r.left) / r.width) * 100}% ${((e.clientY - r.top) / r.height) * 100}%`;
      img.style.transform = 'scale(2)';
    });
    zoom.addEventListener('mouseleave', () => { img.style.transform = ''; });
  }
})();
