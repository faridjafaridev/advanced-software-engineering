/**
 * demo.js — رابط کاربری شبیه‌ساز COM
 * این فایل فقط «مصرف‌کننده»ی ComModel است: دکمه‌ها را به توابع COM وصل می‌کند و لاگ‌های مدل را در کنسول نشان می‌دهد.
 */
(function () {
  'use strict';
  const C = ComModel;
  const $ = id => document.getElementById(id);

  // ----- کنسول: مدل هر رویداد را با یک «نوع» لاگ می‌کند و ما رنگ مناسب می‌دهیم -----
  C.setLogger((kind, text) => {
    $('console').insertAdjacentHTML('beforeend', '<div class="l-' + kind + '">' + esc(text) + '</div>');
    $('console').scrollTop = $('console').scrollHeight;
  });

  // ----- یک ماشین راه دور برای DCOM (رجیستری آن در ابتدا خالی است) -----
  C.createMachine('SERVER01', 30);

  // ----- اشاره‌گرهایی که کاربر در هر مرحله می‌گیرد -----
  const ptr = { calc: null, persist: null, saved: null };
  const mode = () => $('mode').value;

  /** اجرای یک مرحله؛ هر ComError با کد HRESULT در کنسول چاپ می‌شود */
  function step(fn) {
    try { fn(); }
    catch (e) {
      if (e instanceof C.ComError) { $('console').insertAdjacentHTML('beforeend', '<div class="l-err">✗ ' + esc(e.message) + '</div>'); }
      else { $('console').insertAdjacentHTML('beforeend', '<div class="l-err">✗ ' + esc(e) + '</div>'); }
    }
    renderState();
  }
  const need = (p, msg) => { if (!p) throw new Error(msg); return p; };

  /* ---------- مراحل ---------- */
  $('bReg').onclick = () => step(() => {
    C.registerSampleClass(C.localRegistry);                                    // روی ماشین محلی
    if (mode() === 'dcom') C.registerSampleClass(C.machines.SERVER01.registry); // در DCOM باید روی سرور هم ثبت شود
  });

  $('bCreate').onclick = () => step(() => {
    ptr.calc = mode() === 'dcom'
      ? C.CoCreateInstanceEx(C.CLSID_InvoiceCalculator, C.IID.IInvoiceCalculator, 'SERVER01')
      : C.CoCreateInstance(C.CLSID_InvoiceCalculator, C.IID.IInvoiceCalculator);
  });

  $('bCall').onclick = () => step(() => {
    const p = need(ptr.calc, 'اول مرحله‌ی ۲ را بزنید');
    p.SetTaxRate(10); p.AddItem('Book', 1500000, 2); p.AddItem('Pen', 50000, 4); p.GetTotal();
  });

  $('bQI').onclick = () => step(() => { ptr.persist = need(ptr.calc, 'اول مرحله‌ی ۲ را بزنید').QueryInterface(C.IID.IPersistState); });

  $('bSave').onclick = () => step(() => { ptr.saved = need(ptr.persist, 'اول مرحله‌ی ۴ را بزنید').Save(); });

  $('bBad').onclick = () => step(() => need(ptr.calc, 'اول مرحله‌ی ۲ را بزنید').QueryInterface(C.IID.IUnsupported));

  $('bBadArg').onclick = () => step(() => need(ptr.calc, 'اول مرحله‌ی ۲ را بزنید').SetTaxRate(500));

  $('bRelease').onclick = () => step(() => {
    // هر اشاره‌گری که گرفته‌ایم یک مرجع (Ref) نگه داشته؛ باید Release شود
    if (ptr.persist) ptr.persist.Release();
    if (ptr.calc) ptr.calc.Release();
  });

  $('bAfter').onclick = () => step(() => need(ptr.calc, 'اول مرحله‌ی ۲ را بزنید').GetTotal());

  $('bUnreg').onclick = () => step(() => {
    C.localRegistry.unregister(C.CLSID_InvoiceCalculator);
    C.machines.SERVER01.registry.unregister(C.CLSID_InvoiceCalculator);
  });

  $('bClear').onclick = () => { $('console').innerHTML = ''; };

  /* ---------- پنل وضعیت: RefCount اشاره‌گرها + محتویات رجیستری ---------- */
  function renderState() {
    const row = (label, p) => {
      if (!p) return '<div class="kv-row"><dt>' + label + '</dt><dd>—</dd></div>';
      const refs = p.__refs();
      const where = p.__remote ? ' <span class="tag">روی ' + esc(p.__remote) + '</span>' : '';
      return '<div class="kv-row"><dt>' + label + '</dt><dd>' + esc(p.__name) + where + ' — RefCount شیء = <b>' + refs + '</b> ' +
             (refs === 0 ? '<span class="badge bad">نابود شده</span>' : '<span class="badge ok">زنده</span>') + '</dd></div>';
    };
    const reg = (title, r) => '<div class="kv-row"><dt>' + title + '</dt><dd>' +
      (r.entries().length ? r.entries().map(e => '<code>' + esc(e.progId) + '</code> → ' + esc(e.clsid)).join('<br>') : 'خالی') + '</dd></div>';
    $('state').innerHTML = '<dl class="kv">' +
      row('اشاره‌گر calc', ptr.calc) + row('اشاره‌گر persist', ptr.persist) +
      '<div class="kv-row"><dt>اشیای زنده</dt><dd>' + C.liveObjectCount() + '</dd></div>' +
      reg('رجیستری LOCALHOST', C.localRegistry) + reg('رجیستری SERVER01', C.machines.SERVER01.registry) + '</dl>';
  }

  $('mode').onchange = () => { renderState(); };
  renderState();
  $('console').insertAdjacentHTML('beforeend', '<div class="l-dim">آماده. از مرحله‌ی ۱ شروع کنید.</div>');
})();
