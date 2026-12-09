/**
 * tests/tests.js — تست‌های خودکار مولفه (هم در Node و هم در مرورگر اجرا می‌شود)
 * تابع runTests(lib) مولفه را می‌گیرد و فهرست نتایج {title, pass, detail} را برمی‌گرداند.
 * تست = اثبات اینکه مولفه به «قرارداد» خودش عمل می‌کند.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) { module.exports = factory(); }
  else { root.SaeInvoiceTests = factory(); }
}(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  return function runTests(lib) {
    const results = [];
    /** ثبت یک نتیجه */
    function check(title, cond, detail) { results.push({ title, pass: !!cond, detail: cond ? '' : (detail || '') }); }
    /** بررسی اینکه یک تابع خطای InvoiceError می‌اندازد */
    function throwsInvoiceError(title, fn) {
      try { fn(); check(title, false, 'خطا پرتاب نشد'); }
      catch (e) { check(title, e instanceof lib.InvoiceError, String(e)); }
    }

    // ---- محاسبه‌ی پایه ----
    const inv = lib.createInvoice();   // سیاست پیش‌فرض: ۱۰٪
    inv.addItem('کتاب', 1000000, 2);   // ۲٬۰۰۰٬۰۰۰
    inv.addItem('خودکار', 50000, 4);   //   ۲۰۰٬۰۰۰
    let s = inv.getSummary();
    check('جمع کل قبل از تخفیف', s.subtotal === 2200000, s.subtotal);
    check('مالیات پیش‌فرض ۱۰٪', s.tax === 220000, s.tax);
    check('مبلغ نهایی', s.total === 2420000, s.total);

    // ---- تخفیف ----
    inv.setDiscountPercent(10);
    s = inv.getSummary();
    check('تخفیف ۱۰٪ محاسبه می‌شود', s.discount === 220000, s.discount);
    check('مالیات روی مبلغ پس از تخفیف است', s.taxable === 1980000 && s.tax === 198000, s.taxable + '/' + s.tax);

    // ---- ویرایش ردیف‌ها ----
    const id = inv.addItem('دفتر', 100000);
    check('تعداد پیش‌فرض ۱ است', inv.getSummary().items.find(x => x.id === id).quantity === 1);
    inv.updateQuantity(id, 5);
    check('تغییر تعداد', inv.getSummary().items.find(x => x.id === id).lineTotal === 500000);
    inv.removeItem(id);
    check('حذف ردیف', !inv.getSummary().items.some(x => x.id === id));

    // ---- جایگزینی سیاست مالیاتی (رابط موردنیاز) ----
    inv.setTaxPolicy(lib.policies.exempt());
    check('سیاست معاف: مالیات صفر', inv.getSummary().tax === 0);
    inv.setTaxPolicy(lib.policies.tiered([{ upTo: 1000000, rate: 0 }, { upTo: Infinity, rate: 10 }]));
    check('سیاست پلکانی', inv.getSummary().tax === Math.round((1980000 - 1000000) * 0.1), inv.getSummary().tax);
    inv.setTaxPolicy({ name: 'سیاست دلخواه (۵ درصد)', calculate: a => Math.round(a * 0.05) });
    check('سیاست دلخواه کاربر پذیرفته می‌شود', inv.getSummary().tax === 99000, inv.getSummary().tax);
    check('نام سیاست در خلاصه می‌آید', inv.getSummary().taxPolicy === 'سیاست دلخواه (۵ درصد)');

    // ---- اعتبارسنجی ورودی ----
    throwsInvoiceError('نام خالی رد می‌شود', () => inv.addItem('  ', 1000));
    throwsInvoiceError('قیمت منفی رد می‌شود', () => inv.addItem('x', -5));
    throwsInvoiceError('قیمت اعشاری رد می‌شود', () => inv.addItem('x', 10.5));
    throwsInvoiceError('تعداد صفر رد می‌شود', () => inv.addItem('x', 100, 0));
    throwsInvoiceError('تخفیف بالای ۱۰۰ رد می‌شود', () => inv.setDiscountPercent(120));
    throwsInvoiceError('حذف ردیف ناموجود', () => inv.removeItem(9999));
    throwsInvoiceError('سیاست نامعتبر رد می‌شود', () => inv.setTaxPolicy({ name: 'x' }));

    // ---- پنهان‌سازی و استقلال نمونه‌ها ----
    const a = lib.createInvoice(), b = lib.createInvoice();
    a.addItem('الف', 1000);
    check('نمونه‌ها مستقل‌اند', b.getSummary().items.length === 0);
    const copy = a.getSummary(); copy.items.push({ fake: true }); copy.subtotal = 1;
    check('تغییر خروجی، وضعیت داخلی را خراب نمی‌کند', a.getSummary().items.length === 1 && a.getSummary().subtotal === 1000);
    check('رابط مولفه فریز شده است', Object.isFrozen(a));

    // ---- رویداد (Observer) ----
    const c = lib.createInvoice();
    let events = 0;
    const off = c.on('change', () => { events++; });
    c.addItem('ب', 100); c.setDiscountPercent(5);
    check('رویداد change فرستاده می‌شود', events === 2, events);
    off(); c.addItem('ج', 100);
    check('بعد از off رویدادی نمی‌آید', events === 2, events);

    // ---- ذخیره و بازیابی ----
    const d = lib.createInvoice();
    d.addItem('ذخیره', 2000, 3); d.setDiscountPercent(20);
    const saved = JSON.parse(JSON.stringify(d.toJSON()));
    const e = lib.createInvoice(); e.fromJSON(saved);
    check('ذخیره/بازیابی فاکتور یکسان می‌دهد', JSON.stringify(e.getSummary()) === JSON.stringify(d.getSummary()));

    return results;
  };
}));
