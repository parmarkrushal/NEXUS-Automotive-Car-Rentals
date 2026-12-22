// Booking: show the Ahmedabad area dropdown only when "Delivery" is chosen.
(function () {
  const form = document.getElementById('bookForm');
  const box = document.getElementById('deliveryArea');
  if (!form || !box) return;
  const area = box.querySelector('select');
  const sync = () => {
    const delivery = form.querySelector('input[name="delivery"]:checked');
    const on = delivery && delivery.value === 'delivery';
    box.hidden = !on;
    area.required = !!on;
    if (!on) area.value = '';
  };
  form.querySelectorAll('input[name="delivery"]').forEach((r) => r.addEventListener('change', sync));
  sync();
})();
