/**
 * src/api.js — لایه‌ی ارتباط با سرویس‌ها (تنها جایی که React با سرور حرف می‌زند)
 * ----------------------------------------------------------------
 * نکته‌ی Reusability: کلاس ApiClient را دوباره نمی‌نویسیم؛ همان کلاسی را که
 * در assets/app.js ساخته بودیم استفاده می‌کنیم (قبل از این فایل بارگذاری می‌شود).
 */

/** یک نمونه‌ی مشترک برای کل برنامه */
export const api = new ApiClient('api.php');

/**
 * یکسان‌سازی پاسخ نسخه‌های ۱ و ۲ API:
 *  - v2: {success, data, error, meta}
 *  - v1: خود داده (موفق) یا {error} (ناموفق)
 * خروجی همیشه یک شکل ثابت است: {ok, data, error, meta}
 * (کامپوننت‌ها نیازی ندارند بدانند کدام نسخه صدا زده شده)
 */
export function normalize(r) {
  const j = r.json;
  if (j && typeof j === 'object' && 'success' in j) {          // قالب v2
    return { ok: !!j.success, data: j.data, error: j.error, meta: j.meta || null };
  }
  if (r.ok && j) return { ok: true, data: j, error: null, meta: null };   // v1 موفق
  return { ok: false, data: null, error: (j && j.error) || r.text || 'خطای ناشناخته', meta: null };
}

/** خواندن یک «سرویس سیستمی» (registry / changelog / health) — این‌ها همیشه با v2 صدا زده می‌شوند */
export async function fetchSystem(action) {
  const r = await api.call(action, {}, { version: 2 });
  const n = normalize(r);
  if (!n.ok) throw new Error(n.error || 'خطا در ارتباط با سرور');
  return n.data;
}

/** بررسی سلامت سرور + اندازه‌گیری زمان پاسخ (برای نشانگر سبز/قرمز بالای صفحه) */
export async function fetchHealth() {
  const r = await api.call('health', {}, { version: 2 });
  const n = normalize(r);
  if (!n.ok) throw new Error(n.error || 'سرویس در دسترس نیست');
  return { ms: r.ms, version: n.data.app_version, php: n.data.php };
}
