/**
 * services/state.js — حالت سراسری برنامه (با کلاس createStore که یک‌بار نوشته شده)
 *   cart  : سبد خرید  {items: {شناسه‌ی کالا: تعداد}, city, coupon}  — در localStorage ذخیره می‌شود
 *   trace : ردیابی آخرین پیش‌فاکتور/سفارش (کدام سرویس‌ها با چه پروتکلی صدا زده شدند)
 *   productCache : کالاهایی که تا حالا دیده‌ایم (برای نمایش نام و قیمت در سبد بدون درخواست دوباره)
 */
import { createStore } from '../core/store.js';

export const cart = createStore({ items: {}, city: '', coupon: '' }, 'shop.cart.v1');
export const trace = createStore({ list: [], at: 0, kind: '' });
export const productCache = new Map();

export const MAX_PER_LINE = 20;

export const cartActions = {
  qty: (id) => cart.get().items[id] || 0,
  count: () => Object.values(cart.get().items).reduce((s, n) => s + n, 0),
  /** تعداد یک کالا را روی q می‌گذارد (۰ یعنی حذف) */
  set(id, q) {
    const items = { ...cart.get().items };
    if (q <= 0) delete items[id]; else items[id] = Math.min(q, MAX_PER_LINE);
    cart.set({ items });
  },
  clear: () => cart.set({ items: {} }),
};
