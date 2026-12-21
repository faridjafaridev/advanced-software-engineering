/**
 * ui/components.js — اجزای قابل‌استفاده‌ی مجدد رابط کاربری (Reusable UI Components)
 * هر تابع یک «جزء» می‌سازد و در همه‌ی صفحه‌ها (فروشگاه، سبد، سفارش‌ها، سرویس‌ها، WSDL) دوباره استفاده می‌شود؛
 * ظاهر همه‌ی دکمه‌ها، نشان‌ها و حالت‌های خالی/بارگذاری فقط یک‌جا تعریف شده است.
 */
import { h } from '../core/dom.js';

export const Badge = (text, kind = '') => h('span', { class: 'badge ' + kind }, text);
export const Banner = (kind, ...content) => h('div', { class: 'banner ' + kind, role: kind === 'bad' ? 'alert' : null }, ...content);
export const Spinner = () => h('span', { class: 'spinner', 'aria-hidden': 'true' });

/** دکمه: kind = '' | ghost | danger */
export function Button({ label, icon, kind = '', onClick, disabled, type = 'button', block, title }) {
  return h('button', { class: 'btn ' + kind + (block ? ' block' : ''), type, onClick, disabled, title }, icon ? icon + ' ' : null, label);
}

/** اسکلت بارگذاری (Skeleton): تا رسیدن داده، کارت‌های خاکستریِ متحرک نشان می‌دهیم */
export const Skeletons = (n = 4) =>
  h('div', { class: 'grid' }, Array.from({ length: n }, () => h('div', { class: 'card skeleton' }, h('i'), h('i'), h('i'))));

/** حالت خالی یا خطا: آیکون + عنوان + توضیح + دکمه‌ی اختیاری */
export const EmptyState = ({ icon = '🛒', title, text, action }) =>
  h('div', { class: 'card empty' }, h('div', { class: 'ic' }, icon), h('h3', null, title), text ? h('p', null, text) : null, action || null);

/** فیلد فرم با برچسب، راهنما و پیام خطا (دسترس‌پذیر: label به input وصل است) */
export function Field({ label, id, input, hint, error }) {
  input.id = id;
  if (error) input.classList.add('invalid');
  return h('div', null,
    h('label', { for: id }, label),
    input,
    error ? h('div', { class: 'err', role: 'alert' }, error) : (hint ? h('div', { class: 'hint' }, hint) : null));
}

/** لیست «برچسب: مقدار» */
export const KeyValue = (rows) =>
  h('dl', null, rows.filter(Boolean).map(([k, v]) => h('div', { class: 'kv-row' }, h('dt', null, k), h('dd', null, v))));

/** کادر کد با دکمه‌ی کپی */
export function CodeBlock(text) {
  const pre = h('pre', null, text);
  return h('div', null, pre,
    h('div', { class: 'btns' }, h('button', { class: 'ghost', onClick: () => copy(text) }, 'کپی')));
}

/** شمارنده‌ی تعداد (− عدد +) */
export function Stepper({ value, min = 0, max = 99, onChange }) {
  return h('div', { class: 'stepper' },
    h('button', { 'aria-label': 'کم‌کردن', onClick: () => value > min && onChange(value - 1) }, '−'),
    h('span', null, new Intl.NumberFormat('fa-IR').format(value)),
    h('button', { 'aria-label': 'زیاد‌کردن', onClick: () => value < max && onChange(value + 1) }, '+'));
}

/** پیام کوتاه (Toast) */
export function toast(message, kind = '') {
  const box = document.getElementById('toasts');
  const el = h('div', { class: 'toast ' + kind }, message);
  box.appendChild(el);
  setTimeout(() => el.remove(), 2600);
}

export async function copy(text) {
  try { await navigator.clipboard.writeText(text); toast('کپی شد ✓', 'ok'); } catch (e) { toast('کپی نشد', 'bad'); }
}
