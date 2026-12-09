/**
 * demo.js — «مصرف‌کننده‌ی» مولفه‌ی SaeInvoice
 * این فایل هیچ منطق محاسباتی ندارد؛ فقط از رابط عمومی مولفه (SaeInvoice.createInvoice ...) استفاده می‌کند.
 * اگر مولفه را با نسخه‌ی دیگری عوض کنیم و رابطش همان بماند، این فایل بدون تغییر کار می‌کند.
 */
(function () {
  'use strict';
  const $ = id => document.getElementById(id);

  // ----- یک نمونه از مولفه می‌سازیم (سیاست پیش‌فرض: ۱۰٪) -----
  const invoice = SaeInvoice.createInvoice();

  // ----- سیاست‌های مالیاتی قابل انتخاب (پیاده‌سازی‌های رابط ITaxPolicy) -----
  const POLICIES = {
    flat10: () => SaeInvoice.policies.flatRate(10),
    exempt: () => SaeInvoice.policies.exempt(),
    tiered: () => SaeInvoice.policies.tiered([{ upTo: 1000000, rate: 0 }, { upTo: Infinity, rate: 10 }]),
    // یک سیاست «دلخواه»: خود ما در همین فایل نوشتیم و مولفه آن را قبول می‌کند چون name و calculate دارد
    custom: () => ({ name: 'سیاست دلخواه (۵٪)', calculate: amount => Math.round(amount * 0.05) }),
  };

  /* ---------- کنسول رویدادها: شنونده‌ی «change» ---------- */
  function log(text) {
    const el = $('log');
    el.insertAdjacentHTML('afterbegin', '<div class="l-ok">' + new Date().toLocaleTimeString('fa-IR') + ' — ' + esc(text) + '</div>');
  }
  invoice.on('change', e => { log('change ← ' + JSON.stringify(e.detail)); render(); });

  /* ---------- نمایش فاکتور ---------- */
  function render() {
    const s = invoice.getSummary();   // همیشه یک «کپی» از وضعیت است
    $('rows').innerHTML = s.items.map(it =>
      '<tr><td>' + esc(it.name) + '</td><td>' + fa(it.unitPrice) + '</td>' +
      '<td><input class="ltr" style="width:64px;padding:3px 6px" value="' + it.quantity + '" data-qty="' + it.id + '"></td>' +
      '<td>' + fa(it.lineTotal) + '</td><td><button class="ghost" data-del="' + it.id + '" aria-label="حذف">✕</button></td></tr>').join('');
    $('empty').hidden = s.items.length > 0;
    const row = (k, v, cls) => '<div class="kv-row ' + (cls || '') + '"><dt>' + k + '</dt><dd>' + v + '</dd></div>';
    $('sum').innerHTML =
      row('جمع کل', fa(s.subtotal) + ' ریال') +
      row('تخفیف (' + fa(s.discountPercent) + '٪)', fa(s.discount) + ' ریال') +
      row('مبلغ مشمول مالیات', fa(s.taxable) + ' ریال') +
      row('مالیات — ' + esc(s.taxPolicy), fa(s.tax) + ' ریال') +
      row('مبلغ نهایی', fa(s.total) + ' ریال', 'total-row');
  }

  /** اجرای یک عمل روی مولفه؛ اگر مولفه خطا داد (InvoiceError) پیامش را به کاربر نشان می‌دهیم */
  function attempt(fn) {
    try { fn(); $('err').hidden = true; }
    catch (e) {
      $('err').hidden = false;
      $('err').textContent = (e instanceof SaeInvoice.InvoiceError ? '⚠️ ' : '❌ ') + e.message;
    }
  }

  /* ---------- رویدادهای رابط کاربری ---------- */
  $('addForm').addEventListener('submit', ev => {
    ev.preventDefault();
    attempt(() => invoice.addItem($('name').value, Number($('price').value), Number($('qty').value)));
  });
  $('disc').addEventListener('change', () => attempt(() => invoice.setDiscountPercent(Number($('disc').value))));
  $('policy').addEventListener('change', () => attempt(() => invoice.setTaxPolicy(POLICIES[$('policy').value]())));
  $('rows').addEventListener('click', ev => {
    const id = ev.target.dataset && ev.target.dataset.del;
    if (id) attempt(() => invoice.removeItem(Number(id)));
  });
  $('rows').addEventListener('change', ev => {
    const id = ev.target.dataset && ev.target.dataset.qty;
    if (id) attempt(() => invoice.updateQuantity(Number(id), Number(ev.target.value)));
  });
  $('clearBtn').addEventListener('click', () => invoice.clear());
  $('saveBtn').addEventListener('click', () => { $('state').value = JSON.stringify(invoice.toJSON()); toast('وضعیت ذخیره شد'); });
  $('loadBtn').addEventListener('click', () => attempt(() => invoice.fromJSON(JSON.parse($('state').value))));

  /* ---------- مشخصات مولفه از component.json ---------- */
  fetch('component.json').then(r => r.text()).then(t => { $('manifest').textContent = t; })
    .catch(() => { $('manifest').textContent = 'برای دیدن component.json صفحه باید از روی وب‌سرور باز شود.'; });

  // داده‌ی نمونه برای شروع
  invoice.addItem('کتاب مهندسی نرم‌افزار', 1500000, 2);
  invoice.addItem('خودکار', 50000, 4);
})();
