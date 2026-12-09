/**
 * assets/app.js — کلاینت قابل استفاده‌ی مجدد (Reusable API Client) + ابزارهای مشترک رابط کاربری
 * هر صفحه یا برنامه‌ی دیگری هم می‌تواند همین کلاس را برای صدا زدن سرویس‌ها استفاده کند:
 *     const api = new ApiClient('api.php');
 *     const r = await api.call('words', {n: 1250000}, {version: 2});
 */
class ApiClient {
  constructor(base = 'api.php') { this.base = base; }

  /** ساخت آدرس درخواست */
  url(action, params = {}, version = 2) {
    const qs = new URLSearchParams({ v: String(version), action, ...params });
    return this.base + '?' + qs.toString();
  }

  /** ساخت دستور curl معادل (برای کپی در ترمینال) */
  curl(action, params = {}, { version = 2, key = '' } = {}) {
    const abs = new URL(this.url(action, params, version), location.href).href;
    return 'curl ' + (key ? '-H "X-API-Key: ' + key + '" ' : '') + '"' + abs + '"';
  }

  /** فراخوانی سرویس؛ همیشه یک شیء کامل (وضعیت، زمان، سهمیه، متن و JSON) برمی‌گرداند */
  async call(action, params = {}, { version = 2, key = '' } = {}) {
    const url = this.url(action, params, version);
    const t0 = performance.now();
    try {
      const res = await fetch(url, { headers: key ? { 'X-API-Key': key } : {} });
      const text = await res.text();
      let json = null; try { json = JSON.parse(text); } catch (e) {}
      return { ok: res.ok, status: res.status, ms: Math.round(performance.now() - t0), url, text, json,
               remaining: res.headers.get('X-RateLimit-Remaining') };
    } catch (e) {
      return { ok: false, status: 0, ms: Math.round(performance.now() - t0), url, text: 'خطای شبکه: ' + e, json: null, remaining: null };
    }
  }
}

/* ---- پیام کوتاه (Toast) ---- */
function toast(msg) {
  const t = document.getElementById('toast'); if (!t) return;
  t.textContent = msg; t.classList.add('show');
  setTimeout(() => t.classList.remove('show'), 1600);
}

/* ---- کپی در کلیپ‌بورد ---- */
async function copyText(text) {
  try { await navigator.clipboard.writeText(text); toast('کپی شد ✓'); }
  catch (e) { toast('کپی نشد'); }
}

/* ---- تم روشن/تاریک (انتخاب کاربر ذخیره می‌شود) ---- */
(function () { try { const s = localStorage.getItem('theme'); if (s) document.documentElement.dataset.theme = s; } catch (e) {} })();
function toggleTheme() {
  const root = document.documentElement;
  const dark = (root.dataset.theme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')) === 'dark';
  root.dataset.theme = dark ? 'light' : 'dark';
  try { localStorage.setItem('theme', root.dataset.theme); } catch (e) {}
}
