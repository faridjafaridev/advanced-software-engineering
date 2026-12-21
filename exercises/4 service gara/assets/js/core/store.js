/**
 * core/store.js — یک «فروشگاه حالت» (State Store) کوچک به الگوی Observer
 * هر کس می‌تواند subscribe کند و با هر تغییر حالت خبردار شود؛ می‌شود حالت را در localStorage هم نگه داشت.
 * سبد خرید و آخرین ردیابی سرویس‌ها با همین کلاس ساخته شده‌اند (یک کد، چند استفاده — Reusability).
 */
export function createStore(initial, persistKey) {
  let state = initial;
  if (persistKey) {
    try { const saved = localStorage.getItem(persistKey); if (saved) state = { ...initial, ...JSON.parse(saved) }; } catch (e) { /* مهم نیست */ }
  }
  const subscribers = new Set();
  return {
    get: () => state,
    /** patch می‌تواند یک شیء یا تابعی از حالت قبلی باشد */
    set(patch) {
      state = { ...state, ...(typeof patch === 'function' ? patch(state) : patch) };
      if (persistKey) { try { localStorage.setItem(persistKey, JSON.stringify(state)); } catch (e) { /* مهم نیست */ } }
      subscribers.forEach((fn) => fn(state));
    },
    subscribe(fn) { subscribers.add(fn); return () => subscribers.delete(fn); },
  };
}
