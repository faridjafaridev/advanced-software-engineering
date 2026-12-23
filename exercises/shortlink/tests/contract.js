/**
 * tests/contract.js — تست‌های «قرارداد API» (Contract / Integration Tests)
 * ----------------------------------------------------------------------------
 * این تست‌ها API را «از بیرون» و مثل یک مشتری واقعی صدا می‌زنند و بررسی می‌کنند که رفتارِ ثبت‌شده در
 * مستندات (docs/api-reference و openapi.json) دقیقاً همان‌طور که نوشته شده کار می‌کند.
 *
 * اجرا:  ۱) در مرورگر: docs/tests.html      ۲) در ترمینال:  node tests/run-node.js https://دامنه
 * (توجه: هر اجرا ۲ کلید API می‌سازد و هر IP در ساعت ۱۰ کلید می‌تواند بگیرد.)
 *
 * UMD: هم در مرورگر و هم در Node کار می‌کند.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) { module.exports = factory(); }
  else { root.LinkShortContractTests = factory(); }
}(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  /**
   * baseUrl : آدرس کامل API مثل https://دامنه/api/v1
   * sdk     : خروجی linkshort-sdk.js  ({LinkShort, LinkShortError})
   * onResult: (اختیاری) برای نمایش نتیجه‌ی هر تست هم‌زمان با اجرا
   */
  async function runContractTests(baseUrl, sdk, onResult) {
    const { LinkShort, LinkShortError } = sdk;
    const results = [];
    const ctx = {};                                   // داده‌ی مشترک بین تست‌ها (کلید، کد لینک‌ها، ...)

    /** اجرای یک تست؛ اگر استثنا پرتاب شود (assert شکست بخورد) تست رد می‌شود */
    async function step(id, title, fn) {
      const t0 = Date.now();
      let r;
      try { await fn(); r = { id, title, pass: true, ms: Date.now() - t0, error: '' }; }
      catch (e) { r = { id, title, pass: false, ms: Date.now() - t0, error: (e && e.message) || String(e) }; }
      results.push(r);
      if (onResult) onResult(r);
    }
    const assert = (cond, msg) => { if (!cond) throw new Error(msg || 'assertion failed'); };
    /** انتظار می‌رود فراخوانی با خطای مشخص شکست بخورد */
    async function expectError(promise, status, code) {
      try { await promise; } catch (e) {
        assert(e instanceof LinkShortError, 'خطای غیر API: ' + e);
        assert(e.status === status, 'کد وضعیت ' + e.status + ' به‌جای ' + status);
        if (code) assert(e.code === code, 'کد خطا ' + e.code + ' به‌جای ' + code);
        return e;
      }
      throw new Error('انتظار خطای ' + status + ' می‌رفت ولی درخواست موفق شد');
    }
    /** درخواست خام (برای بررسی کد وضعیت و هدرها که SDK پنهان می‌کند) */
    const raw = (method, path, opts) => fetch(baseUrl + path, Object.assign({ method }, opts));
    const anon = new LinkShort({ baseUrl });
    const stamp = Date.now().toString(36);

    // ---------------- عمومی ----------------
    await step('T01', 'GET /health سالم است', async () => {
      const h = await anon.health(); assert(h.status === 'ok' && h.version, JSON.stringify(h));
    });
    await step('T02', 'GET /openapi.json قرارداد معتبر برمی‌گرداند', async () => {
      const spec = await (await raw('GET', '/openapi.json')).json();
      assert(spec.openapi && spec.paths['/links'] && spec.paths['/keys'], 'ساختار OpenAPI ناقص است');
    });
    await step('T03', 'مسیر ناموجود: 404 با قالب خطای استاندارد', async () => {
      const r = await raw('GET', '/no-such-path'); const j = await r.json();
      assert(r.status === 404 && j.error.code === 'not_found', r.status + ' ' + JSON.stringify(j));
    });

    // ---------------- کلید API ----------------
    await step('T04', 'POST /keys با نام نامعتبر: 422 و جزئیات فیلد', async () => {
      const e = await expectError(anon.createKey('ab'), 422, 'validation_error');
      assert(e.details && e.details.name, 'details.name وجود ندارد');
    });
    await step('T05', 'POST /keys با ایمیل نامعتبر: 422', async () => { await expectError(anon.createKey('برنامه‌ی تست', 'not-an-email'), 422, 'validation_error'); });
    await step('T06', 'POST /keys کلید می‌دهد (201، پیشوند sk_)', async () => {
      const r = await raw('POST', '/keys', { headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name: 'contract-test-' + stamp }) });
      const k = await r.json();
      assert(r.status === 201 && /^sk_[0-9a-f]{32}$/.test(k.api_key), r.status + ' ' + JSON.stringify(k));
      ctx.key = k.api_key; ctx.api = new LinkShort({ baseUrl, apiKey: ctx.key });
    });
    await step('T07', 'درخواست بدون کلید: 401 missing_api_key', async () => { await expectError(anon._request('POST', '/links', { url: 'https://example.com' }, false), 401, 'missing_api_key'); });
    await step('T08', 'کلید اشتباه: 401 invalid_api_key', async () => { await expectError(new LinkShort({ baseUrl, apiKey: 'sk_wrong' }).me(), 401, 'invalid_api_key'); });
    await step('T09', 'GET /me اطلاعات کلید را می‌دهد و سقف نرخ را اعلام می‌کند', async () => {
      const me = await ctx.api.me();
      assert(me.name === 'contract-test-' + stamp && me.limits.requests_per_minute > 0, JSON.stringify(me));
    });
    await step('T10', 'هدرهای X-RateLimit-* در هر پاسخ هست و کم می‌شود', async () => {
      await ctx.api.me(); const a = ctx.api.rateLimit.remaining; await ctx.api.me(); const b = ctx.api.rateLimit.remaining;
      assert(ctx.api.rateLimit.limit > 0 && b === a - 1, 'remaining: ' + a + ' → ' + b);
    });

    // ---------------- ساخت لینک ----------------
    await step('T11', 'POST /links: 201 و هدر Location و بدنه‌ی درست', async () => {
      const r = await raw('POST', '/links', { headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + ctx.key, 'X-API-Key': ctx.key }, body: JSON.stringify({ url: 'https://example.com/page?x=1' }) });
      const l = await r.json();
      assert(r.status === 201, 'status ' + r.status);
      assert(r.headers.get('Location') && r.headers.get('Location').indexOf('/links/' + l.code) > 0, 'Location نادرست');
      assert(l.code.length === 6 && l.short_url.indexOf('/s/' + l.code) > 0 && l.clicks === 0 && l.expires_at === null, JSON.stringify(l));
      ctx.link = l;
    });
    await step('T12', 'POST /links با alias و انقضا', async () => {
      ctx.aliasCode = 'ct-' + stamp;
      const l = await ctx.api.createLink({ url: 'https://example.org/', alias: ctx.aliasCode, expires_in_days: 7 });
      assert(l.code === ctx.aliasCode && l.expires_at, JSON.stringify(l));
    });
    await step('T13', 'alias تکراری: 409 alias_taken', async () => { await expectError(ctx.api.createLink({ url: 'https://example.org/2', alias: ctx.aliasCode }), 409, 'alias_taken'); });
    await step('T14', 'نشانی با پروتکل javascript: رد می‌شود (422 + details.url)', async () => {
      const e = await expectError(ctx.api.createLink({ url: 'javascript:alert(1)' }), 422, 'validation_error'); assert(e.details.url, 'details.url ندارد');
    });
    await step('T15', 'alias نامعتبر و alias رزروشده: 422', async () => {
      await expectError(ctx.api.createLink({ url: 'https://example.com', alias: 'a b' }), 422, 'validation_error');
      await expectError(ctx.api.createLink({ url: 'https://example.com', alias: 'api' }), 422, 'validation_error');
    });
    await step('T16', 'expires_in_days نامعتبر (۰ و ۴۰۰): 422', async () => {
      await expectError(ctx.api.createLink({ url: 'https://example.com', expires_in_days: 0 }), 422, 'validation_error');
      await expectError(ctx.api.createLink({ url: 'https://example.com', expires_in_days: 400 }), 422, 'validation_error');
    });
    await step('T17', 'بدنه‌ی JSON خراب: 400 invalid_json', async () => {
      const r = await raw('POST', '/links', { headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + ctx.key, 'X-API-Key': ctx.key }, body: '{bad json' });
      const j = await r.json(); assert(r.status === 400 && j.error.code === 'invalid_json', r.status + ' ' + JSON.stringify(j));
    });

    // ---------------- خواندن و فهرست ----------------
    await step('T18', 'GET /links/{code} همان لینک را برمی‌گرداند', async () => {
      const l = await ctx.api.getLink(ctx.link.code); assert(l.url === 'https://example.com/page?x=1' && l.code === ctx.link.code);
    });
    await step('T19', 'GET /links: جدیدترین اول و total درست', async () => {
      const p = await ctx.api.listLinks({ limit: 10 });
      assert(p.total === 2 && p.items.length === 2 && p.items[0].code === ctx.aliasCode, JSON.stringify(p.items.map((i) => i.code)));
    });
    await step('T20', 'صفحه‌بندی: limit و offset', async () => {
      const p = await ctx.api.listLinks({ limit: 1, offset: 1 });
      assert(p.items.length === 1 && p.items[0].code === ctx.link.code && p.limit === 1 && p.offset === 1, JSON.stringify(p));
    });
    await step('T21', 'limit نامعتبر: 422', async () => { await expectError(ctx.api._request('GET', '/links?limit=abc', undefined, true), 422, 'validation_error'); });

    // ---------------- ریدایرکت و آمار ----------------
    await step('T22', 'GET /s/{code}: ریدایرکت 302 به مقصد', async () => {
      const res = await fetch(ctx.link.short_url, { redirect: 'manual' });
      // در مرورگر پاسخ ریدایرکت «مات» است (opaqueredirect)؛ در Node می‌توان هدر Location را دید
      if (res.type === 'opaqueredirect') return;
      assert(res.status === 302 && res.headers.get('location') === 'https://example.com/page?x=1', res.status + ' ' + res.headers.get('location'));
    });
    await step('T23', 'GET /links/{code}/stats: یک کلیک، ۳۰ روز، ارجاع‌دهنده', async () => {
      const s = await ctx.api.getStats(ctx.link.code);
      assert(s.total_clicks === 1 && s.daily.length === 30 && s.daily[29].clicks === 1, JSON.stringify(s).slice(0, 200));
      assert(s.referrers.length >= 1, 'referrers خالی است');
    });

    // ---------------- مالکیت و حذف ----------------
    await step('T24', 'کلید دیگر به لینک من دسترسی ندارد: 404 (نه 403)', async () => {
      const k2 = await anon.createKey('contract-test-other-' + stamp);
      await expectError(new LinkShort({ baseUrl, apiKey: k2.api_key }).getLink(ctx.link.code), 404, 'link_not_found');
    });
    await step('T25', 'DELETE /links/{code}: 204 بدون بدنه', async () => {
      const r = await raw('DELETE', '/links/' + ctx.aliasCode, { headers: { 'Authorization': 'Bearer ' + ctx.key, 'X-API-Key': ctx.key } });
      assert(r.status === 204 && (await r.text()) === '', 'status ' + r.status);
    });
    await step('T26', 'بعد از حذف: GET و لینک کوتاه هر دو 404', async () => {
      await expectError(ctx.api.getLink(ctx.aliasCode), 404, 'link_not_found');
      const origin = new URL(ctx.link.short_url).origin;
      const res = await fetch(origin + new URL(ctx.link.short_url).pathname.replace(ctx.link.code, ctx.aliasCode), { redirect: 'manual' });
      assert(res.status === 404, 'لینک حذف‌شده status ' + res.status);
    });
    await step('T27', 'روش نامجاز روی مسیر موجود: 405 + هدر Allow', async () => {
      const r = await raw('DELETE', '/links', { headers: { 'Authorization': 'Bearer ' + ctx.key, 'X-API-Key': ctx.key } });
      assert(r.status === 405 && r.headers.get('Allow'), 'status ' + r.status);
    });

    // ---------------- پاک‌سازی ----------------
    try { await ctx.api.deleteLink(ctx.link.code); } catch (e) { /* مهم نیست */ }
    return results;
  }

  return { runContractTests };
}));
