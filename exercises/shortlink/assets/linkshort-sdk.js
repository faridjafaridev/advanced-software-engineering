/**
 * linkshort-sdk.js — کتابخانه‌ی کلاینت (SDK) سرویس ShortLink برای جاوااسکریپت
 * ----------------------------------------------------------------------------
 * این فایل دو کار می‌کند:
 *   ۱) صفحه‌های خودِ سایت (UI) برای صدا زدن API از همین کتابخانه استفاده می‌کنند؛ یعنی «ما خودمان هم
 *      مشتری API خودمان هستیم» (Dogfooding) و هر مشکل API زودتر دیده می‌شود.
 *   ۲) توسعه‌دهنده‌های دیگر می‌توانند همین فایل را در پروژه‌ی خودشان (مرورگر یا Node.js 18+) استفاده کنند.
 *
 * مثال:
 *   const api = new LinkShort({ baseUrl: 'https://دامنه/api/v1', apiKey: 'sk_…' });
 *   const link = await api.createLink({ url: 'https://example.com/long', alias: 'demo' });
 *   console.log(link.short_url);
 *
 * UMD: هم با <script> و هم با require('./linkshort-sdk.js') کار می‌کند.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) { module.exports = factory(); }
  else { root.LinkShortSDK = factory(); }
}(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  /** خطای API: کد HTTP (status)، کد ماشینی (code) و پیام فارسی (message) را نگه می‌دارد */
  class LinkShortError extends Error {
    constructor(status, code, message, details) {
      super(message);
      this.name = 'LinkShortError';
      this.status = status;       // مثل 404 (برای خطای شبکه 0)
      this.code = code;           // مثل alias_taken — برای تصمیم‌گیری در کد
      this.details = details || null;   // مثلاً پیام هر فیلد در خطای 422
    }
  }

  class LinkShort {
    /** options: { baseUrl, apiKey, fetch } — fetch را فقط در تست می‌دهیم */
    constructor(options) {
      const o = options || {};
      this.baseUrl = (o.baseUrl || 'api/v1').replace(/\/+$/, '');
      this.apiKey = o.apiKey || '';
      this._fetch = o.fetch || ((...args) => fetch(...args));
      this.rateLimit = null;      // آخرین وضعیت سقف نرخ: {limit, remaining, reset}
    }

    /** هسته‌ی ارتباط: همه‌ی متدها از همین یک تابع می‌گذرند (تکرار کد صفر) */
    async _request(method, path, body, needsAuth) {
      const headers = { Accept: 'application/json' };
      if (needsAuth) {
        if (!this.apiKey) throw new LinkShortError(0, 'no_api_key', 'کلید API تنظیم نشده است');
        // هر دو هدر فرستاده می‌شود؛ بعضی هاست‌ها Authorization را حذف می‌کنند و X-API-Key جایگزین است
        headers.Authorization = 'Bearer ' + this.apiKey;
        headers['X-API-Key'] = this.apiKey;
      }
      if (body !== undefined) headers['Content-Type'] = 'application/json';

      let res;
      try {
        res = await this._fetch(this.baseUrl + path, { method, headers, body: body !== undefined ? JSON.stringify(body) : undefined });
      } catch (e) {
        throw new LinkShortError(0, 'network_error', 'ارتباط با سرور برقرار نشد');
      }
      const limit = res.headers.get('X-RateLimit-Limit');
      if (limit !== null) {
        this.rateLimit = { limit: +limit, remaining: +res.headers.get('X-RateLimit-Remaining'), reset: +res.headers.get('X-RateLimit-Reset') };
      }
      if (res.status === 204) return null;                  // موفق و بدون بدنه (مثل حذف)

      const text = await res.text();
      let data = null;
      try { data = JSON.parse(text); } catch (e) { /* JSON نیست */ }
      if (!res.ok) {
        const err = (data && data.error) || {};
        throw new LinkShortError(res.status, err.code || 'http_' + res.status, err.message || 'خطای سرور (' + res.status + ')', err.details);
      }
      return data;
    }

    // ---- عمومی (بدون کلید) ----
    health() { return this._request('GET', '/health', undefined, false); }
    createKey(name, email) { return this._request('POST', '/keys', { name, email: email || undefined }, false); }

    // ---- نیازمند کلید ----
    me() { return this._request('GET', '/me', undefined, true); }
    /** input: { url, alias?, expires_in_days? } */
    createLink(input) { return this._request('POST', '/links', input, true); }
    listLinks(opts) {
      const o = opts || {};
      const q = new URLSearchParams();
      if (o.limit) q.set('limit', o.limit);
      if (o.offset) q.set('offset', o.offset);
      const s = q.toString();
      return this._request('GET', '/links' + (s ? '?' + s : ''), undefined, true);
    }
    getLink(code) { return this._request('GET', '/links/' + encodeURIComponent(code), undefined, true); }
    deleteLink(code) { return this._request('DELETE', '/links/' + encodeURIComponent(code), undefined, true); }
    getStats(code) { return this._request('GET', '/links/' + encodeURIComponent(code) + '/stats', undefined, true); }

    /** همه‌ی لینک‌ها را صفحه‌به‌صفحه می‌خواند (مثلاً برای خروجی CSV) */
    async listAll() {
      const all = [];
      for (let offset = 0; ; offset += 100) {
        const page = await this.listLinks({ limit: 100, offset });
        all.push(...page.items);
        if (all.length >= page.total || !page.items.length) return all;
      }
    }
  }

  return { LinkShort, LinkShortError };
}));
