/**
 * views/cart.js — کشوی سبد خرید + محاسبه‌ی زنده + ثبت سفارش
 * -----------------------------------------------------------------
 * اینجا «همکاری سرویس‌ها» دیده می‌شود: صفحه فقط با «سرویس سفارش» (REST) حرف می‌زند؛ آن سرویس در پشت صحنه
 * کاتالوگ (REST) ، قیمت‌گذاری (SOAP) و ارسال (REST) را صدا می‌زند و نتیجه را برمی‌گرداند.
 * با هر تغییر سبد/شهر/کد تخفیف، یک «پیش‌فاکتور» (POST /quotes) گرفته می‌شود که چیزی را ذخیره نمی‌کند.
 */
import { h, mount } from '../core/dom.js';
import { rial, debounce, enDigits } from '../core/format.js';
import { catalogApi, shippingApi, ordersApi } from '../services/api.js';
import { cart, cartActions, productCache, trace, MAX_PER_LINE } from '../services/state.js';
import { Banner, Button, EmptyState, Field, KeyValue, Spinner, Stepper, toast, Badge } from '../ui/components.js';
import { TraceList } from '../ui/TraceList.js';

export function CartDrawer() {
  const st = { cities: [], quote: null, quoteError: null, quoting: false, submitting: false, submitError: '', order: null, seq: 0 };

  // ---------- عناصر ثابت فرم (یک‌بار ساخته می‌شوند تا هنگام تایپ، فوکوس از دست نرود) ----------
  const citySel = h('select', { onChange: () => cart.set({ city: citySel.value }) }, h('option', { value: '' }, 'انتخاب شهر…'));
  const couponInput = h('input', { class: 'ltr', placeholder: 'SAE10 ، WELCOME ، VIP20', value: cart.get().coupon,
    onChange: () => cart.set({ coupon: couponInput.value.trim().toUpperCase() }) });
  const nameInput = h('input', { placeholder: 'نام و نام خانوادگی', autocomplete: 'name' });
  const phoneInput = h('input', { class: 'ltr', placeholder: '09121234567', inputMode: 'numeric', autocomplete: 'tel' });
  const errName = h('div', { class: 'err', role: 'alert' });
  const errPhone = h('div', { class: 'err', role: 'alert' });

  const linesBox = h('div');
  const summaryBox = h('div');
  const errBox = h('div');
  const actionBox = h('div');
  const body = h('div', { class: 'body' });

  const formView = h('div', { class: 'stack' },
    linesBox,
    h('div', null, Field({ label: 'شهر مقصد (سرویس ارسال)', id: 'cart-city', input: citySel }),
      Field({ label: 'کد تخفیف (سرویس قیمت‌گذاری)', id: 'cart-coupon', input: couponInput, hint: 'برای امتحان: SAE10' })),
    summaryBox,
    h('div', null, Field({ label: 'نام و نام خانوادگی', id: 'cart-name', input: nameInput }), errName,
      Field({ label: 'شماره موبایل', id: 'cart-phone', input: phoneInput }), errPhone),
    errBox, actionBox);

  // ---------- کشو ----------
  const overlay = h('div', { class: 'overlay', onClick: () => close() });
  const drawer = h('aside', { class: 'drawer', role: 'dialog', 'aria-modal': 'true', 'aria-label': 'سبد خرید' },
    h('header', null, h('h3', { style: { margin: 0 } }, '🛒 سبد خرید'), h('button', { class: 'ghost', 'aria-label': 'بستن', onClick: () => close() }, '✕')),
    body);

  function open() { overlay.classList.add('open'); drawer.classList.add('open'); ensureData(); drawAll(); refreshQuote(); }
  function close() { overlay.classList.remove('open'); drawer.classList.remove('open'); st.order = null; }

  /** فهرست شهرها (یک‌بار) و اطلاعات کالاهای داخل سبد که هنوز در حافظه نیستند */
  async function ensureData() {
    if (!st.cities.length) {
      try {
        st.cities = (await shippingApi.cities()).items;
        st.cities.forEach((c) => citySel.appendChild(h('option', { value: c.city }, c.city + ' — ' + c.zone_name)));
        citySel.value = cart.get().city;
      } catch (e) { toast('دریافت فهرست شهرها ناموفق بود', 'bad'); }
    }
    const missing = Object.keys(cart.get().items).filter((id) => !productCache.has(+id));
    await Promise.all(missing.map((id) => catalogApi.get(id).then((p) => productCache.set(p.id, p)).catch(() => {})));
    if (missing.length) drawLines();
  }

  // ---------- رسم بخش‌ها ----------
  function drawLines() {
    const ids = Object.keys(cart.get().items);
    mount(linesBox, ids.map((id) => {
      const p = productCache.get(+id);
      const q = cart.get().items[id];
      return h('div', { class: 'cart-line' },
        h('span', { class: 'ic' }, p ? p.icon : '📦'),
        h('div', { class: 'info' }, h('div', { class: 't' }, p ? p.name : 'کالا #' + id), h('div', { class: 'muted' }, p ? rial(p.price * q) : '')),
        Stepper({ value: q, min: 0, max: p ? Math.min(p.stock, MAX_PER_LINE) : MAX_PER_LINE, onChange: (n) => cartActions.set(+id, n) }));
    }));
  }

  function drawSummary() {
    const q = st.quote;
    if (!cart.get().city) return mount(summaryBox, Banner('info', 'شهر مقصد را انتخاب کنید تا هزینه‌ی ارسال و مبلغ نهایی محاسبه شود.'));
    if (st.quoteError) return mount(summaryBox, Banner('bad', '⚠️ ', st.quoteError));
    if (!q) return mount(summaryBox, h('div', { class: 'muted' }, Spinner(), ' در حال محاسبه…'));
    const row = (k, v, cls = '') => h('div', { class: 'sum-row ' + cls }, h('span', null, k), h('span', null, v));
    mount(summaryBox, h('div', { class: 'card' },
      row('جمع کالاها', rial(q.subtotal)),
      q.discount ? row('تخفیف (' + q.coupon + ' — ' + q.discountPercent + '٪)', '− ' + rial(q.discount), 'ok') : null,
      row('مالیات (' + q.taxRate + '٪)', rial(q.tax)),
      row('هزینه‌ی ارسال — ' + q.zone, rial(q.shipping)),
      row('زمان تحویل', q.deliveryTime),
      row('مبلغ قابل پرداخت', rial(q.grandTotal), 'total'),
      st.quoting ? h('div', { class: 'muted' }, 'به‌روزرسانی…') : null));
  }

  function drawAction() {
    mount(actionBox, Button({ label: st.submitting ? 'در حال ثبت…' : 'ثبت سفارش', icon: st.submitting ? null : '✅', block: true,
      disabled: st.submitting || !st.quote || !!st.quoteError, onClick: submit }));
    mount(errBox, st.submitError ? Banner('bad', st.submitError) : null);
  }

  /** نمای بعد از ثبت موفق سفارش */
  function drawSuccess() {
    const o = st.order;
    mount(body, h('div', { class: 'stack' },
      Banner('ok', '✅ سفارش شما ثبت شد'),
      KeyValue([['شماره سفارش', h('b', null, o.id)], ['مبلغ پرداختی', rial(o.grandTotal)], ['زمان تحویل', o.deliveryTime], ['شهر', o.city]]),
      h('h3', null, 'مسیر پردازش (همکاری سرویس‌ها)'), TraceList(o.trace),
      h('div', { class: 'btns' },
        Button({ label: 'مشاهده سفارش‌ها', onClick: () => { st.order = null; close(); location.hash = '#/orders'; } }),
        Button({ label: 'ادامه‌ی خرید', kind: 'ghost', onClick: () => { st.order = null; close(); location.hash = '#/shop'; } }))));
  }

  function drawAll() {
    if (st.order) return drawSuccess();
    if (!Object.keys(cart.get().items).length) {
      return mount(body, EmptyState({ icon: '🛒', title: 'سبد خرید خالی است', text: 'از فروشگاه کالا اضافه کنید.',
        action: Button({ label: 'مشاهده‌ی کالاها', onClick: () => { close(); location.hash = '#/shop'; } }) }));
    }
    mount(body, formView);
    drawLines(); drawSummary(); drawAction();
  }

  // ---------- پیش‌فاکتور زنده (سرویس سفارش ← سه سرویس دیگر) ----------
  const refreshQuote = debounce(async () => {
    const { items, city, coupon } = cart.get();
    const ids = Object.keys(items);
    const mySeq = ++st.seq;                      // برای نادیده‌گرفتن پاسخ‌های قدیمی
    if (!ids.length || !city) { st.quote = null; st.quoteError = null; drawSummary(); drawAction(); return; }
    st.quoting = true; drawSummary();
    try {
      const q = await ordersApi.quote({ items: ids.map((id) => ({ productId: +id, quantity: items[id] })), city, coupon });
      if (mySeq !== st.seq) return;
      st.quote = q; st.quoteError = null;
      trace.set({ list: q.trace, at: Date.now(), kind: 'پیش‌فاکتور' });
    } catch (e) {
      if (mySeq !== st.seq) return;
      st.quote = null; st.quoteError = e.message;
    }
    st.quoting = false; drawSummary(); drawAction();
  }, 350);

  // ---------- ثبت سفارش ----------
  async function submit() {
    const name = nameInput.value.trim();
    const phone = enDigits(phoneInput.value).replace(/\s+/g, '');
    errName.textContent = name.length < 2 ? 'نام و نام خانوادگی را وارد کنید' : '';
    errPhone.textContent = /^0?9\d{9}$/.test(phone) ? '' : 'شماره موبایل معتبر نیست (مثل 09121234567)';
    nameInput.classList.toggle('invalid', !!errName.textContent);
    phoneInput.classList.toggle('invalid', !!errPhone.textContent);
    if (errName.textContent || errPhone.textContent) return;

    const { items, city, coupon } = cart.get();
    st.submitting = true; st.submitError = ''; drawAction();
    try {
      const order = await ordersApi.create({
        items: Object.keys(items).map((id) => ({ productId: +id, quantity: items[id] })),
        city, coupon, customer: { name, phone },
      });
      trace.set({ list: order.trace, at: Date.now(), kind: 'ثبت سفارش' });
      st.order = order; st.quote = null;
      productCache.clear();                      // موجودی‌ها تغییر کرده‌اند
      cartActions.clear(); cart.set({ coupon: '' }); couponInput.value = '';
      window.dispatchEvent(new Event('catalog-changed'));
      toast('سفارش ثبت شد', 'ok');
      drawAll();
    } catch (e) { st.submitError = e.message; }
    st.submitting = false; if (!st.order) drawAction();
  }

  // هر تغییر سبد (از هر جای برنامه) → رسم دوباره و محاسبه‌ی مجدد
  cart.subscribe(() => { if (drawer.classList.contains('open')) { drawAll(); } refreshQuote(); });

  return { nodes: [overlay, drawer], open, close };
}
