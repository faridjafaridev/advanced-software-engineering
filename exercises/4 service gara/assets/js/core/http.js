/**
 * core/http.js — لایه‌ی ارتباط با سرویس‌ها (تنها جایی که از fetch استفاده می‌شود)
 *   HttpClient  ← پایه: هر درخواست HTTP، با اندازه‌گیری زمان و بدون پرتاب استثنا
 *   RestClient  ← ارث‌بری از HttpClient: JSON ، تبدیل خطاها به ApiError
 * (کلاس SoapClient در core/soap.js هم از HttpClient ارث می‌برد؛ یعنی منطق fetch فقط یک‌بار نوشته شده — Reusability)
 */

/** خطای سرویس: کد وضعیت HTTP و پیام فارسی سرور را نگه می‌دارد */
export class ApiError extends Error {
  constructor(status, message, details) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.details = details;
  }
}

export class HttpClient {
  constructor(baseUrl = '') { this.baseUrl = baseUrl; }

  /** درخواست خام؛ هرگز استثنا پرتاب نمی‌کند (خطای شبکه با networkError مشخص می‌شود) */
  async request(method, path, { body, headers } = {}) {
    const url = this.baseUrl + path;
    const t0 = performance.now();
    try {
      const res = await fetch(url, { method, headers, body });
      const text = await res.text();
      return { ok: res.ok, status: res.status, ms: Math.round(performance.now() - t0), text, url, headers: res.headers };
    } catch (e) {
      return { ok: false, status: 0, ms: Math.round(performance.now() - t0), text: '', url, networkError: true };
    }
  }
}

export class RestClient extends HttpClient {
  /** فراخوانی کامل: داده + کد وضعیت + زمان. در خطا ApiError پرتاب می‌کند */
  async call(method, path, body) {
    const hasBody = body !== undefined;
    const r = await this.request(method, path, {
      body: hasBody ? JSON.stringify(body) : undefined,
      headers: { Accept: 'application/json', ...(hasBody ? { 'Content-Type': 'application/json' } : {}) },
    });
    if (r.networkError) throw new ApiError(0, 'ارتباط با سرور برقرار نشد');
    let data = null;
    try { data = JSON.parse(r.text); } catch (e) { /* JSON نیست */ }
    if (!r.ok) throw new ApiError(r.status, (data && data.error && data.error.message) || 'خطای سرور (' + r.status + ')', data && data.error && data.error.details);
    if (data === null) throw new ApiError(502, 'پاسخ سرور JSON نیست');
    return { data, status: r.status, ms: r.ms, headers: r.headers };
  }

  // میان‌برها: فقط داده را برمی‌گردانند
  get(path) { return this.call('GET', path).then((r) => r.data); }
  post(path, body) { return this.call('POST', path, body === undefined ? {} : body).then((r) => r.data); }
  del(path) { return this.call('DELETE', path).then((r) => r.data); }
}
