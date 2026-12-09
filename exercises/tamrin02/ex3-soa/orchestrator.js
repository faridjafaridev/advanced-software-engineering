/**
 * orchestrator.js — «هماهنگ‌کننده» (Orchestrator) و مصرف‌کننده‌ی دو سرویس مستقل
 * -----------------------------------------------------------------------------
 * این فایل هیچ‌یک از منطق‌های «ارسال» یا «قیمت‌گذاری» را ندارد؛ فقط:
 *   ۱) هر دو سرویس را (موازی) صدا می‌زند         → callService
 *   ۲) نتیجه‌ها را به یک سفارش واحد ترکیب می‌کند  → buildOrder      (Service Composition)
 *   ۳) خطاها را قابل‌فهم توضیح می‌دهد             → explainFailure
 * UMD: هم در مرورگر و هم در Node (برای تست خودکار).
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) { module.exports = factory(); }
  else { root.Orchestrator = factory(); }
}(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  /**
   * فراخوانی یک سرویس. هرگز استثنا پرتاب نمی‌کند؛ همیشه یک شیء نتیجه برمی‌گرداند:
   * {ok, status, ms, json, text, error}
   * fetchFn را از بیرون می‌گیریم تا در تست بتوانیم یک fetch ساختگی بدهیم (Dependency Injection).
   */
  async function callService(fetchFn, baseUrl, params, timeoutMs) {
    const sep = baseUrl.indexOf('?') >= 0 ? '&' : '?';
    const url = baseUrl + sep + new URLSearchParams(params).toString();
    const t0 = Date.now();
    const ctrl = typeof AbortController !== 'undefined' ? new AbortController() : null;
    const timer = ctrl ? setTimeout(() => ctrl.abort(), timeoutMs || 8000) : null;
    try {
      const res = await fetchFn(url, ctrl ? { signal: ctrl.signal } : {});
      const text = await res.text();
      let json = null;
      try { json = JSON.parse(text); } catch (e) { /* پاسخ JSON نیست */ }
      return { ok: res.status >= 200 && res.status < 300 && !!json && json.ok === true,
               status: res.status, ms: Date.now() - t0, json, text, url,
               error: json && json.error ? json.error : (json ? null : 'پاسخ JSON نیست') };
    } catch (e) {
      return { ok: false, status: 0, ms: Date.now() - t0, json: null, text: '', url,
               error: e && e.name === 'AbortError' ? 'زمان پاسخ‌گویی تمام شد' : 'ارتباط برقرار نشد' };
    } finally { if (timer) clearTimeout(timer); }
  }

  /** ترکیب خروجی دو سرویس به یک سفارش. اگر هرکدام شکست بخورد، سفارش کامل نمی‌شود و علت هر کدام گزارش می‌شود. */
  function buildOrder(shipping, pricing) {
    const errors = [];
    if (!shipping.ok) errors.push({ service: 'shipping-service (PHP)', message: explainFailure(shipping, 'PHP') });
    if (!pricing.ok) errors.push({ service: 'pricing-service (Python)', message: explainFailure(pricing, 'Python') });
    if (errors.length) return { ok: false, errors };

    const p = pricing.json.data, s = shipping.json.data;
    return {
      ok: true, errors: [],
      breakdown: {
        amount: p.amount, discount: p.discount, taxable: p.taxable, tax: p.tax,
        shipping: s.cost, grandTotal: p.total_before_shipping + s.cost,
        delivery: s.delivery_time, zone: s.zone_name, coupon: p.coupon,
      },
    };
  }

  /** پیام مناسب برای هر نوع خطا (به‌ویژه اشتباهات رایج تنظیم هاست) */
  function explainFailure(r, language) {
    if (r.status === 0) return r.error + ' — آدرس سرویس یا وضعیت سرور را بررسی کنید.';
    if (!r.json) {
      // سورس کد به‌جای اجرا نمایش داده شده؛ یعنی وب‌سرور آن زبان را اجرا نمی‌کند
      if (r.text && r.text.indexOf('<?php') >= 0) return 'سرور، PHP را اجرا نکرد و سورس فایل را برگرداند (HTTP ' + r.status + '). صفحه باید از روی هاست دارای PHP باز شود.';
      if (r.text && r.text.indexOf('#!/usr/bin/env python') >= 0) return 'CGI فعال نیست و سورس pricing.py نمایش داده شد. فایل .htaccess و مجوز ۷۵۵ را بررسی کنید.';
      if (language === 'Python') {
        return 'پاسخ JSON نیست (HTTP ' + r.status + '). روی هاست باید pricing.py مجوز ۷۵۵ داشته باشد و CGI فعال باشد (فایل .htaccess).';
      }
      return 'پاسخ JSON نیست (HTTP ' + r.status + ').';
    }
    return r.error || ('خطای HTTP ' + r.status);
  }

  return { callService, buildOrder, explainFailure };
}));
