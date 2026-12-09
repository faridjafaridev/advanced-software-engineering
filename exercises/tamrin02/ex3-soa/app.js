/**
 * app.js — رابط کاربری برنامه‌ی «سفارش آنلاین» (فقط DOM)
 * منطق صدا زدن سرویس‌ها و ترکیب نتیجه در orchestrator.js است؛ اینجا فقط فرم را می‌خوانیم و نتیجه را نشان می‌دهیم.
 */
(function () {
  'use strict';
  const $ = id => document.getElementById(id);
  const DEFAULT_URLS = { php: 'service-php/index.php', py: 'service-python/pricing.py' };
  const BROKEN_PY = 'service-python/__down__.py';        // آدرس عمداً اشتباه برای «شبیه‌سازی خرابی»
  const FALLBACK_CITIES = ['ساری', 'بابل', 'آمل', 'قائمشهر', 'تهران', 'کرج', 'رشت', 'قزوین', 'اصفهان', 'شیراز', 'مشهد', 'تبریز', 'اهواز'];

  /* ---------- آدرس سرویس‌ها: در مرورگر ذخیره می‌شود (برای تست روی آدرس‌های دیگر مثل localhost:8001) ---------- */
  try {
    $('urlPhp').value = localStorage.getItem('ex3.urlPhp') || DEFAULT_URLS.php;
    $('urlPy').value = localStorage.getItem('ex3.urlPy') || DEFAULT_URLS.py;
  } catch (e) {}
  const saveUrls = () => { try { localStorage.setItem('ex3.urlPhp', $('urlPhp').value); localStorage.setItem('ex3.urlPy', $('urlPy').value); } catch (e) {} };
  $('urlPhp').addEventListener('change', saveUrls); $('urlPy').addEventListener('change', saveUrls);

  const call = (base, params) => Orchestrator.callService(window.fetch.bind(window), base.trim(), params, 8000);
  const phpUrl = () => $('urlPhp').value;
  const pyUrl = () => $('urlPy').value;

  /* ---------- نمایش وضعیت سلامت هر سرویس ---------- */
  async function ping(which) {
    const dot = $(which === 'php' ? 'dotPhp' : 'dotPy'), st = $(which === 'php' ? 'statusPhp' : 'statusPy');
    dot.className = 'dot'; st.textContent = 'در حال بررسی…';
    const r = await call(which === 'php' ? phpUrl() : pyUrl(), { op: 'health' });
    dot.className = 'dot ' + (r.ok ? 'up' : 'down');
    st.textContent = r.ok ? 'سالم • ' + r.json.language + ' • ' + r.ms + ' ms'
                          : 'ناسالم: ' + Orchestrator.explainFailure(r, which === 'php' ? 'PHP' : 'Python');
    return r;
  }
  $('healthPhp').onclick = () => ping('php');
  $('healthPy').onclick = () => ping('py');

  /* ---------- نمایش قرارداد سرویس (op=describe) ---------- */
  async function describe(which) {
    const r = await call(which === 'php' ? phpUrl() : pyUrl(), { op: 'describe' });
    $('contract').hidden = false;
    $('contract').textContent = r.json ? JSON.stringify(r.json, null, 2) : Orchestrator.explainFailure(r, which === 'php' ? 'PHP' : 'Python');
  }
  $('descPhp').onclick = () => describe('php');
  $('descPy').onclick = () => describe('py');

  /* ---------- شبیه‌سازی خرابی سرویس Python ---------- */
  $('breakPy').onclick = () => {
    const broken = pyUrl() === BROKEN_PY;
    $('urlPy').value = broken ? DEFAULT_URLS.py : BROKEN_PY;
    $('breakPy').textContent = broken ? 'شبیه‌سازی خرابی' : 'برگرداندن سرویس';
    saveUrls(); ping('py');
  };

  /* ---------- فهرست شهرها از سرویس PHP (اگر در دسترس نبود، فهرست محلی) ---------- */
  async function loadCities() {
    const r = await call(phpUrl(), { op: 'cities' });
    const names = r.ok ? r.json.data.map(c => c.city) : FALLBACK_CITIES;
    $('city').innerHTML = names.map(n => '<option>' + esc(n) + '</option>').join('');
  }

  /* ---------- نمایش پاسخ یک سرویس ---------- */
  function resultCard(title, tagClass, tagText, r) {
    return '<div class="card"><h3>' + title + ' <span class="tag ' + tagClass + '">' + tagText + '</span> ' +
      '<span class="badge ' + (r.ok ? 'ok' : 'bad') + '">HTTP ' + r.status + '</span> <span class="muted">' + r.ms + ' ms</span></h3>' +
      '<p class="muted" style="direction:ltr;text-align:left;margin:0 0 6px">GET ' + esc(r.url) + '</p>' +
      (r.json ? '<pre>' + esc(JSON.stringify(r.json, null, 2)) + '</pre>'
              : '<div class="banner bad">' + esc(r.error || 'بدون پاسخ') + '</div>') + '</div>';
  }

  /* ---------- ثبت سفارش ---------- */
  $('orderForm').addEventListener('submit', async ev => {
    ev.preventDefault();
    $('orderErr').hidden = true;
    const city = $('city').value, weight = $('weight').value.trim(), amount = $('amount').value.trim(), coupon = $('coupon').value.trim();
    if (!weight || !amount) { $('orderErr').hidden = false; $('orderErr').textContent = 'وزن و مبلغ را وارد کنید.'; return; }

    $('submit').disabled = true; $('submit').textContent = 'در حال فراخوانی سرویس‌ها…';
    const pricingParams = { op: 'quote', amount };
    if (coupon) pricingParams.coupon = coupon;

    // هر دو سرویس «هم‌زمان» صدا زده می‌شوند (چون مستقل‌اند)
    const [shipping, pricing] = await Promise.all([
      call(phpUrl(), { op: 'quote', city, weight }),
      call(pyUrl(), pricingParams),
    ]);
    const order = Orchestrator.buildOrder(shipping, pricing);

    // ---- فاکتور نهایی یا خطاها ----
    let html = '';
    if (order.ok) {
      const b = order.breakdown;
      const row = (k, v, cls) => '<div class="kv-row ' + (cls || '') + '"><dt>' + k + '</dt><dd>' + v + '</dd></div>';
      html += '<div class="card"><h3>🧾 سفارش نهایی <span class="tag">ترکیب دو سرویس</span></h3><dl class="kv">' +
        row('مبلغ کالاها', fa(b.amount) + ' ریال') +
        row('تخفیف' + (b.coupon ? ' (' + esc(b.coupon) + ')' : ''), fa(b.discount) + ' ریال') +
        row('مبلغ مشمول مالیات', fa(b.taxable) + ' ریال') +
        row('مالیات', fa(b.tax) + ' ریال') +
        row('هزینه‌ی ارسال به ' + esc(city) + ' (' + esc(b.zone) + ')', fa(b.shipping) + ' ریال') +
        row('زمان تحویل', esc(b.delivery)) +
        row('مبلغ قابل پرداخت', fa(b.grandTotal) + ' ریال', 'total-row') + '</dl></div>';
    } else {
      html += '<div class="banner bad"><b>سفارش کامل نشد.</b> هر سرویس مستقل است؛ علت را برای هرکدام ببینید:<ul class="list">' +
        order.errors.map(e => '<li><b>' + esc(e.service) + ':</b> ' + esc(e.message) + '</li>').join('') + '</ul></div>';
    }
    html += '<div class="grid">' + resultCard('سرویس ارسال', 'php', 'PHP', shipping) +
            resultCard('سرویس قیمت‌گذاری', 'py', 'Python', pricing) + '</div>';
    $('result').innerHTML = html; $('result').hidden = false;
    $('submit').disabled = false; $('submit').textContent = 'محاسبه‌ی سفارش (فراخوانی هر دو سرویس)';
    ping('php'); ping('py');   // وضعیت سلامت را هم به‌روز کن
  });

  loadCities(); ping('php'); ping('py');
})();
