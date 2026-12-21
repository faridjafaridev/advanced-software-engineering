/**
 * views/shop.js — صفحه‌ی فروشگاه: جستجو، فیلتر دسته، مرتب‌سازی و کارت کالاها
 * داده‌ها از «سرویس کاتالوگ (REST)» می‌آیند. جستجو و فیلتر روی «سرور» انجام می‌شود (query string)، نه در مرورگر.
 */
import { h, mount } from '../core/dom.js';
import { rial, debounce } from '../core/format.js';
import { catalogApi } from '../services/api.js';
import { cart, cartActions, productCache, MAX_PER_LINE } from '../services/state.js';
import { Badge, Button, EmptyState, Skeletons, Stepper, toast } from '../ui/components.js';

const SORTS = [['', 'مرتب‌سازی: پیش‌فرض'], ['price:asc', 'ارزان‌ترین'], ['price:desc', 'گران‌ترین'], ['name:asc', 'نام (الف تا ی)']];

/** یک کارت کالا. اشتراک در سبد (cart.subscribe) باعث می‌شود دکمه‌ی «افزودن» و شمارنده همیشه به‌روز باشند */
function ProductCard(p, cleanups) {
  const foot = h('div', { class: 'foot' });
  const draw = () => {
    const q = cartActions.qty(p.id);
    mount(foot,
      h('span', { class: 'price' }, rial(p.price)),
      p.stock === 0 ? Badge('ناموجود', 'bad')
        : q === 0 ? Button({ label: 'افزودن', icon: '➕', onClick: () => { cartActions.set(p.id, 1); toast('به سبد اضافه شد', 'ok'); } })
        : Stepper({ value: q, min: 0, max: Math.min(p.stock, MAX_PER_LINE), onChange: (n) => cartActions.set(p.id, n) }));
  };
  cleanups.push(cart.subscribe(draw));
  draw();
  return h('article', { class: 'card product' },
    h('div', { class: 'pic', 'aria-hidden': 'true' }, p.icon),
    h('div', { class: 'name' }, p.name),
    h('div', null, Badge(p.category), ' ', p.stock > 0 && p.stock <= 5 ? Badge('فقط ' + p.stock + ' عدد', 'warn') : null),
    h('div', { class: 'muted' }, p.description),
    foot);
}

export function ShopView() {
  const st = { q: '', category: '', sort: '', loading: true, error: null, items: [], categories: [] };
  const cleanups = [];                                 // لغو اشتراک کارت‌ها هنگام رسم دوباره
  const chipsBox = h('div', { class: 'chips-filter' });
  const countLbl = h('span', { class: 'muted' });
  const gridBox = h('div');

  const search = h('input', { type: 'search', placeholder: '🔎 جستجوی کالا…', 'aria-label': 'جستجوی کالا',
    onInput: debounce(() => { st.q = search.value.trim(); load(); }, 300) });   // debounce: با هر حرف درخواست نفرست
  const sortSel = h('select', { 'aria-label': 'مرتب‌سازی', onChange: () => { st.sort = sortSel.value; load(); } },
    SORTS.map(([v, t]) => h('option', { value: v }, t)));

  function drawChips() {
    const all = [{ name: '', label: 'همه' }, ...st.categories.map((c) => ({ name: c.name, label: c.name + ' (' + new Intl.NumberFormat('fa-IR').format(c.count) + ')' }))];
    mount(chipsBox, all.map((c) => h('button', { class: 'chip-btn' + (st.category === c.name ? ' active' : ''),
      onClick: () => { st.category = c.name; drawChips(); load(); } }, c.label)));
  }

  function drawGrid() {
    cleanups.splice(0).forEach((fn) => fn());
    if (st.loading) return mount(gridBox, Skeletons(8));
    if (st.error) return mount(gridBox, EmptyState({ icon: '⚠️', title: 'دریافت کالاها ممکن نشد', text: st.error,
      action: Button({ label: 'تلاش دوباره', onClick: load }) }));
    countLbl.textContent = new Intl.NumberFormat('fa-IR').format(st.items.length) + ' کالا';
    if (!st.items.length) return mount(gridBox, EmptyState({ icon: '🔍', title: 'کالایی پیدا نشد', text: 'عبارت جستجو یا دسته را تغییر دهید.' }));
    mount(gridBox, h('div', { class: 'grid' }, st.items.map((p) => ProductCard(p, cleanups))));
  }

  let seq = 0;                                         // شماره‌ی آخرین درخواست؛ پاسخ‌های قدیمی (دیررسیده) نادیده گرفته می‌شوند
  async function load() {
    const mySeq = ++seq;
    st.loading = true; st.error = null; drawGrid();
    try {
      const [sortKey, order] = st.sort.split(':');
      const [list, cats] = await Promise.all([
        catalogApi.list({ q: st.q, category: st.category, sort: sortKey, order }),
        st.categories.length ? Promise.resolve({ items: st.categories }) : catalogApi.categories(),
      ]);
      if (mySeq !== seq) return;                         // درخواست جدیدتری فرستاده شده است
      st.items = list.items; st.categories = cats.items;
      st.items.forEach((p) => productCache.set(p.id, p));   // برای نمایش در سبد
    } catch (e) { if (mySeq !== seq) return; st.error = e.message; }
    st.loading = false; drawChips(); drawGrid();
  }

  // وقتی سفارشی ثبت/لغو شود موجودی عوض شده؛ فهرست را دوباره بخوان
  const onChanged = () => load();
  window.addEventListener('catalog-changed', onChanged);

  const root = h('section', null,
    h('div', { class: 'toolbar pull card' }, h('div', { class: 'grow' }, search), h('div', null, sortSel)),
    h('div', { class: 'toolbar' }, chipsBox, countLbl),
    gridBox);
  root.__cleanup = () => { cleanups.forEach((fn) => fn()); window.removeEventListener('catalog-changed', onChanged); };
  load();
  return root;
}
