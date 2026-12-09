/**
 * src/hooks.js — Hook های سفارشی (منطق قابل استفاده‌ی مجدد بین کامپوننت‌ها)
 * ----------------------------------------------------------------
 * Hook یعنی تابعی که با آن به «حالت» (state) و «چرخه‌ی عمر» (effect) کامپوننت دسترسی پیدا می‌کنیم.
 * نام همه‌ی Hook ها با use شروع می‌شود. اینجا سه Hook ساختیم تا کد کامپوننت‌ها تمیز بماند.
 */
const { useState, useEffect } = React;

/**
 * useLocalStorage — مثل useState ولی مقدار در مرورگر ذخیره می‌شود (با رفرش از بین نمی‌رود).
 * برای ذخیره‌ی تنظیمات (نسخه‌ی API، کلید) و تاریخچه‌ی درخواست‌ها استفاده شده.
 */
export function useLocalStorage(key, initial) {
  // مقدار اولیه یک بار از localStorage خوانده می‌شود (تابع داخل useState فقط بار اول اجرا می‌شود)
  const [value, setValue] = useState(() => {
    try {
      const saved = localStorage.getItem(key);
      return saved !== null ? JSON.parse(saved) : initial;
    } catch (e) { return initial; }       // اگر ذخیره‌سازی در دسترس نبود، مقدار پیش‌فرض
  });
  // هر بار مقدار عوض شد، دوباره ذخیره می‌شود
  useEffect(() => {
    try { localStorage.setItem(key, JSON.stringify(value)); } catch (e) { /* مهم نیست */ }
  }, [key, value]);
  return [value, setValue];
}

/**
 * useAsync — اجرای یک کار ناهمزمان (مثل fetch) و نگه‌داشتن سه وضعیت: loading / data / error
 * خروجی: {loading, data, error, retry}  —  retry برای دکمه‌ی «تلاش دوباره» است.
 */
export function useAsync(fn, deps) {
  const [state, setState] = useState({ loading: true, data: null, error: null });
  const [tick, setTick] = useState(0);           // با تغییر tick، افکت دوباره اجرا می‌شود
  useEffect(() => {
    let alive = true;                            // اگر کامپوننت حذف شد، نتیجه را نادیده بگیر
    setState(s => ({ ...s, loading: true, error: null }));
    fn()
      .then(data => { if (alive) setState({ loading: false, data, error: null }); })
      .catch(err => { if (alive) setState({ loading: false, data: null, error: err.message }); });
    return () => { alive = false; };
  }, [...deps, tick]);
  return { ...state, retry: () => setTick(t => t + 1) };
}

/**
 * useHashTab — تب فعال را با بخش # آدرس هماهنگ می‌کند (مثلاً index.php#/changelog)
 * نتیجه: دکمه‌ی Back مرورگر کار می‌کند و می‌شود لینک مستقیم به یک تب داد.
 */
export function useHashTab(allowed, fallback) {
  const read = () => {
    const h = location.hash.replace('#/', '');
    return allowed.includes(h) ? h : fallback;
  };
  const [tab, setTab] = useState(read);
  useEffect(() => {
    const onChange = () => setTab(read());
    window.addEventListener('hashchange', onChange);
    return () => window.removeEventListener('hashchange', onChange);   // پاک‌سازی
  }, []);
  const go = (t) => { location.hash = '#/' + t; };
  return [tab, go];
}
