/** تست هماهنگ‌کننده با fetch ساختگی:  node test-orchestrator.js */
const O = require('./orchestrator.js');
let pass = 0, total = 0;
const ok = (t, c, d) => { total++; if (c) pass++; console.log((c ? '✅ ' : '❌ ') + t + (c ? '' : ' → ' + d)); };

// fetch ساختگی: بر اساس آدرس، پاسخ سرویس مربوطه را می‌دهد
const fakeFetch = (routes) => async (url) => {
  for (const key of Object.keys(routes)) if (url.indexOf(key) >= 0) {
    const r = routes[key]; if (r instanceof Error) throw r;
    return { status: r.status, text: async () => r.body };
  }
  throw new Error('no route');
};
const shipOK = { status: 200, body: JSON.stringify({ ok: true, data: { cost: 520000, delivery_time: '۱ تا ۲ روز', zone_name: 'داخل استان' } }) };
const priceOK = { status: 200, body: JSON.stringify({ ok: true, data: { amount: 5000000, discount: 500000, taxable: 4500000, tax: 450000, total_before_shipping: 4950000, coupon: 'SAE10' } }) };

(async () => {
  const f = fakeFetch({ 'ship': shipOK, 'price': priceOK });
  const [s, p] = await Promise.all([O.callService(f, 'http://x/ship', { op: 'quote' }), O.callService(f, 'http://x/price', { op: 'quote' })]);
  ok('callService موفق', s.ok && p.ok && s.status === 200);
  const order = O.buildOrder(s, p);
  ok('ترکیب: جمع نهایی = قیمت + ارسال', order.ok && order.breakdown.grandTotal === 4950000 + 520000, JSON.stringify(order));

  const f2 = fakeFetch({ 'ship': shipOK, 'price': { status: 500, body: '<html>Internal Server Error</html>' } });
  const [s2, p2] = await Promise.all([O.callService(f2, 'http://x/ship', {}), O.callService(f2, 'http://x/price', {})]);
  const o2 = O.buildOrder(s2, p2);
  ok('خطای یک سرویس، سفارش را ناموفق می‌کند', !o2.ok && o2.errors.length === 1 && o2.errors[0].service.indexOf('Python') >= 0);
  ok('راهنمای مخصوص CGI پایتون', o2.errors[0].message.indexOf('۷۵۵') >= 0, o2.errors[0].message);

  const f3 = fakeFetch({ 'ship': new Error('network'), 'price': priceOK });
  const s3 = await O.callService(f3, 'http://x/ship', {});
  ok('خطای شبکه استثنا پرتاب نمی‌کند', !s3.ok && s3.status === 0);

  const f4 = fakeFetch({ 'ship': { status: 422, body: JSON.stringify({ ok: false, error: 'شهر پشتیبانی نمی‌شود' }) }, 'price': priceOK });
  const s4 = await O.callService(f4, 'http://x/ship', {});
  ok('خطای دامنه (۴۲۲) با پیام سرویس', !s4.ok && s4.error === 'شهر پشتیبانی نمی‌شود', s4.error);
  ok('آدرس با ? قبلی درست ساخته می‌شود', (await O.callService(fakeFetch({ 'a?x=1&op=q': shipOK }), 'http://x/a?x=1', { op: 'q' })).ok);

  console.log('\n' + pass + ' / ' + total + ' تست قبول شد');
  process.exit(pass === total ? 0 : 1);
})();
