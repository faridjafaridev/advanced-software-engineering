/**
 * ui/TraceList.js — نمایش «ردیابی» یک پیش‌فاکتور/سفارش: سرویس سفارش چه سرویس‌هایی را با چه پروتکلی و در چه زمانی صدا زده است
 * (همین جزء در سبد خرید، صفحه‌ی سفارش‌ها و صفحه‌ی سرویس‌ها استفاده می‌شود)
 */
import { h } from '../core/dom.js';
import { Badge } from './components.js';

const TITLES = { catalog: 'کاتالوگ', pricing: 'قیمت‌گذاری', shipping: 'ارسال', orders: 'سفارش' };

export function TraceList(list) {
  const max = Math.max(1, ...list.map((t) => t.ms));
  return h('div', null, list.map((t, i) =>
    h('div', { class: 'trace-row' },
      h('span', { class: 'muted' }, new Intl.NumberFormat('fa-IR').format(i + 1)),
      h('span', null, h('b', null, TITLES[t.service] || t.service), ' ', Badge(t.protocol, t.protocol === 'SOAP' ? 'soap' : 'rest'), ' ',
        h('code', null, t.operation)),
      h('span', { class: 'muted ltr' }, 'HTTP ' + t.status + ' • ' + t.ms + ' ms'),
      h('div', { class: 'bar', style: { width: Math.max(4, Math.round(t.ms / max * 100)) + '%' } }))));
}
