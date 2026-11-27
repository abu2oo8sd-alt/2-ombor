const tg = window.Telegram?.WebApp;
if (tg) { tg.ready(); tg.expand(); }
const form = document.getElementById('orderForm');
const button = document.getElementById('submitBtn');
const result = document.getElementById('result');
form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const payload = {
    service_type: document.getElementById('service').value,
    request_text: document.getElementById('description').value.trim() + (document.getElementById('area').value.trim() ? '\nMaydon/o‘lcham: ' + document.getElementById('area').value.trim() : ''),
    budget: document.getElementById('budget').value.trim(),
    phone: document.getElementById('phone').value.trim()
  };
  if (!payload.service_type || !payload.request_text || !payload.phone) return;
  button.disabled = true; button.querySelector('span').textContent = 'YUBORILMOQDA...'; result.hidden = true;
  try {
    const response = await fetch('/api/orders', {method:'POST',headers:{'Content-Type':'application/json','X-Telegram-Init-Data':tg?.initData || ''},body:JSON.stringify(payload)});
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Buyurtmani yuborib bo‘lmadi.');
    form.hidden = true; result.hidden = false; result.textContent = `Buyurtmangiz qabul qilindi! Buyurtma raqami: #${data.order_id}. Adminlar tez orada siz bilan bog‘lanadi.`;
    tg?.HapticFeedback?.notificationOccurred('success');
  } catch (error) { result.hidden = false; result.textContent = error.message; tg?.HapticFeedback?.notificationOccurred('error'); }
  finally { button.disabled = false; button.querySelector('span').textContent = 'BUYURTMA YUBORISH'; }
});
