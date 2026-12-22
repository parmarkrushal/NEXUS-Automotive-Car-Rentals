// Sovereign Prestige Fleet - Interactive 3D Card Tilt & Parallax Sheen
// Standalone vanilla script (Runs directly via file:// without any server)

function init3DTilt(selector = '.car-card-3d-tilt') {
  const cards = document.querySelectorAll(selector);

  cards.forEach(card => {
    if (!card.querySelector('.tilt-glare-sheen')) {
      const sheen = document.createElement('div');
      sheen.className = 'tilt-glare-sheen';
      card.appendChild(sheen);
    }

    const sheen = card.querySelector('.tilt-glare-sheen');

    card.addEventListener('mousemove', (e) => {
      const rect = card.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;

      const centerX = rect.width / 2;
      const centerY = rect.height / 2;

      const rotateX = -((y - centerY) / centerY) * 12;
      const rotateY = ((x - centerX) / centerX) * 12;

      card.style.transform = `perspective(1000px) rotateX(${rotateX.toFixed(2)}deg) rotateY(${rotateY.toFixed(2)}deg) scale3d(1.025, 1.025, 1.025)`;

      if (sheen) {
        const sheenX = (x / rect.width) * 100;
        const sheenY = (y / rect.height) * 100;
        sheen.style.background = `radial-gradient(circle at ${sheenX}% ${sheenY}%, rgba(255, 255, 255, 0.18) 0%, rgba(212, 175, 55, 0.08) 35%, transparent 70%)`;
        sheen.style.opacity = '1';
      }
    });

    card.addEventListener('mouseleave', () => {
      card.style.transform = 'perspective(1000px) rotateX(0deg) rotateY(0deg) scale3d(1, 1, 1)';
      card.style.transition = 'transform 0.5s cubic-bezier(0.16, 1, 0.3, 1)';
      if (sheen) {
        sheen.style.opacity = '0';
        sheen.style.transition = 'opacity 0.5s ease';
      }
    });

    card.addEventListener('mouseenter', () => {
      card.style.transition = 'none';
      if (sheen) sheen.style.transition = 'none';
    });
  });
}

// Attach to window for standalone browser usage
if (typeof window !== 'undefined') {
  window.init3DTilt = init3DTilt;
}
