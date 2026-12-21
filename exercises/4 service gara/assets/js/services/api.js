/**
 * services/api.js — «مشتری»‌های چهار سرویس (تنها جایی که آدرس سرویس‌ها نوشته شده)
 * بقیه‌ی برنامه فقط این توابع را صدا می‌زند و نمی‌داند پشت آن‌ها REST است یا SOAP.
 *
 * Reusability: تابع resource() یک بار نوشته شده و برای «کالاها» و «سفارش‌ها» هر دو استفاده می‌شود.
 */
import { RestClient, HttpClient } from '../core/http.js';

/** ساخت query string از یک شیء (مقدارهای خالی حذف می‌شوند) */
export function toQuery(params = {}) {
  const q = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => { if (v !== undefined && v !== null && v !== '') q.set(k, v); });
  const s = q.toString();
  return s ? '?' + s : '';
}

/**
 * عملیات استاندارد REST روی یک «منبع» (Resource):
 *   list  ← GET    /collection?...      get ← GET /collection/{id}
 *   create← POST   /collection         remove ← DELETE /collection/{id}
 */
export function resource(client, collection) {
  const base = collection.replace(/\/$/, '');
  return {
    list: (params) => client.get(collection + toQuery(params)),
    get: (id) => client.get(base + '/' + encodeURIComponent(id)),
    create: (body) => client.post(collection, body),
    remove: (id) => client.del(base + '/' + encodeURIComponent(id)),
  };
}

// ---- سرویس‌ها (آدرس‌های نسبی؛ روی هر دامنه‌ای کار می‌کند) ----
const catalogClient = new RestClient('api/catalog');
const shippingClient = new RestClient('api/shipping');
const ordersClient = new RestClient('api/orders');
const registryClient = new RestClient('api');
const pricingHttp = new HttpClient('api/pricing');

/** سرویس ۱: کاتالوگ (REST) */
export const catalogApi = {
  ...resource(catalogClient, '/products'),
  categories: () => catalogClient.get('/categories'),
};

/** سرویس ۲: ارسال (REST) */
export const shippingApi = {
  cities: () => shippingClient.get('/cities'),
};

/** سرویس ۴: سفارش (REST) — هماهنگ‌کننده‌ی سه سرویس دیگر */
export const ordersApi = {
  ...resource(ordersClient, '/'),
  quote: (body) => ordersClient.post('/quotes', body),   // پیش‌فاکتور (ذخیره نمی‌شود)
};

/** کشف سرویس: فهرست سرویس‌ها از رجیستری سرور */
export const registryApi = { services: () => registryClient.get('/') };

/** سرویس ۳: قیمت‌گذاری (SOAP) — آدرس سرویس و WSDL */
export const pricingApi = {
  wsdlUrl: 'api/pricing/?wsdl',
  async wsdl() {
    const r = await pricingHttp.request('GET', '/?wsdl');
    if (!r.ok) throw new Error('دریافت WSDL ناموفق بود (HTTP ' + r.status + ')');
    return r.text;
  },
};

/** بررسی سلامت یک سرویس: GET روی ریشه‌ی آن. خروجی: {ok, ms, status} */
export async function pingService(name) {
  const base = { catalog: 'api/catalog', shipping: 'api/shipping', pricing: 'api/pricing', orders: 'api/orders' }[name];
  const r = await new HttpClient(base).request('GET', '/');
  return { ok: r.ok, ms: r.ms, status: r.status };
}
