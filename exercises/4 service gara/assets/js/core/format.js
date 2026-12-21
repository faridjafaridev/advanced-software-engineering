/** core/format.js — قالب‌بندی عدد، پول و تاریخ فارسی (یک‌جا نوشته و همه‌جا استفاده می‌شود) */
export const fa = (n) => Number(n).toLocaleString('fa-IR');
export const rial = (n) => fa(n) + ' ریال';
export const faDate = (iso) => {
  const d = new Date(iso);
  return isNaN(d) ? '' : d.toLocaleDateString('fa-IR') + ' ' + d.toLocaleTimeString('fa-IR', { hour: '2-digit', minute: '2-digit' });
};
/** تبدیل ارقام فارسی به انگلیسی (برای ارسال به سرور) */
export const enDigits = (s) => String(s).replace(/[۰-۹]/g, (d) => '۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g, (d) => '٠١٢٣٤٥٦٧٨٩'.indexOf(d));
/** تأخیر برای debounce: فقط آخرین فراخوانی در بازه‌ی ms اجرا می‌شود */
export function debounce(fn, ms) {
  let t;
  return (...args) => { clearTimeout(t); t = setTimeout(() => fn(...args), ms); };
}
