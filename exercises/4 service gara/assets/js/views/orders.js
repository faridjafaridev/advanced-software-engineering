/**
 * views/orders.js — صفحه‌ی سفارش‌ها (همه‌ی عملیات REST روی منبع «orders»)
 *   GET /orders        ← فهرست سفارش‌ها            DELETE /orders/{id} ← لغو سفارش
 * لغو سفارش دو مرحله‌ای است (اولین کلیک «تأیید؟» می‌پرسد) تا اشتباهی کاری انجام نشود — اصل UX.
 */
import { h, mount } from '../core/dom.js';
import { rial, faDate } from '../core/format.js';
import { ordersApi } from '../services/api.js';
import { Badge, Button, EmptyState, KeyValue, Skeletons, toast } from '../ui/components.js';
import { TraceList } from '../ui/TraceList.js';

const STATUS = { confirmed: ['ثبت‌شده', 'ok'], cancelled: ['لغوشده', 'bad'] };

/** کارت یک سفارش با جزئیات قابل‌باز‌شدن */
function OrderCard(order, onChanged) {
  const [statusText, statusKind] = STATUS[order.status] || [order.status, ''];
  let armed = false;                                    // آیا کاربر یک‌بار روی «لغو» زده است؟
  const cancelBtn = h('button', { class: 'btn danger' }, 'لغو سفارش');

  cancelBtn.addEventListener('click', async () => {
    if (!armed) {                                       // کلیک اول: درخواست تأیید
      armed = true; cancelBtn.textContent = 'مطمئنید؟ برای تأیید دوباره بزنید';
      setTimeout(() => { armed = false; cancelBtn.textContent = 'لغو سفارش'; }, 3500);
      return;
    }
    cancelBtn.disabled = true;
    try {
      await ordersApi.remove(order.id);                 // DELETE /orders/{id}
      toast('سفارش لغو شد و موجودی به کاتالوگ برگشت', 'ok');
      window.dispatchEvent(new Event('catalog-changed'));
      onChanged();
    } catch (e) { toast(e.message, 'bad'); cancelBtn.disabled = false; }
  });

  return h('details', { class: 'card' },
    h('summary', null, h('b', null, order.id), ' ', Badge(statusText, statusKind), ' ',
      h('span', { class: 'muted' }, faDate(order.createdAt) + ' • ' + order.city + ' • '), h('b', null, rial(order.grandTotal))),
    h('div', { class: 'stack', style: { marginTop: '10px' } },
      KeyValue([['مشتری', order.customer.name + ' — ' + order.customer.phone], ['زمان تحویل', order.deliveryTime]]),
      h('div', null, order.lines.map((l) => h('div', { class: 'cart-line' }, h('span', { class: 'ic' }, l.icon),
        h('div', { class: 'info' }, h('div', { class: 't' }, l.name), h('div', { class: 'muted' }, l.quantity + ' × ' + rial(l.unitPrice))),
        h('b', null, rial(l.lineTotal))))),
      KeyValue([['جمع کالاها', rial(order.subtotal)], order.discount ? ['تخفیف (' + order.coupon + ')', rial(order.discount)] : null,
        ['مالیات', rial(order.tax)], ['هزینه‌ی ارسال', rial(order.shipping)], ['مبلغ پرداختی', h('b', null, rial(order.grandTotal))]]),
      h('h3', null, 'مسیر پردازش سرویس‌ها'), TraceList(order.trace || []),
      order.status === 'confirmed' ? h('div', { class: 'btns' }, cancelBtn) : null));
}

export function OrdersView() {
  const box = h('div');

  async function load() {
    mount(box, Skeletons(2));
    try {
      const r = await ordersApi.list({ limit: 30 });
      if (!r.items.length) {
        return mount(box, EmptyState({ icon: '📦', title: 'هنوز سفارشی ثبت نشده', text: 'از فروشگاه کالا انتخاب کنید و سفارش بدهید.',
          action: Button({ label: 'رفتن به فروشگاه', onClick: () => { location.hash = '#/shop'; } }) }));
      }
      mount(box, h('div', { class: 'stack' }, r.items.map((o) => OrderCard(o, load))));
    } catch (e) {
      mount(box, EmptyState({ icon: '⚠️', title: 'دریافت سفارش‌ها ممکن نشد', text: e.message, action: Button({ label: 'تلاش دوباره', onClick: load }) }));
    }
  }

  load();
  return h('section', null, h('h2', { class: 'view-title' }, '📦 سفارش‌های من'), box);
}
