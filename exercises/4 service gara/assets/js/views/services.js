/**
 * views/services.js — نقشه‌ی سرویس‌ها: کشف سرویس (Service Discovery) + سلامت + ردیابی همکاری
 * فهرست سرویس‌ها از رجیستری سرور (GET /api/) می‌آید؛ هیچ سرویسی در این فایل ثابت نوشته نشده است.
 */
import { h, mount } from '../core/dom.js';
import { registryApi, pingService } from '../services/api.js';
import { trace } from '../services/state.js';
import { Badge, Button, EmptyState, Skeletons } from '../ui/components.js';
import { TraceList } from '../ui/TraceList.js';

/** کارت یک سرویس با نشانگر سلامت */
function ServiceCard(s) {
  const dot = h('span', { class: 'dot' });
  const status = h('span', { class: 'muted' }, 'در حال بررسی…');
  // سلامت: یک GET ساده روی ریشه‌ی سرویس
  pingService(s.name).then((r) => {
    dot.className = 'dot ' + (r.ok ? 'up' : 'down');
    status.textContent = r.ok ? 'سالم • ' + r.ms + ' ms' : 'ناسالم (HTTP ' + r.status + ')';
  });
  return h('article', { class: 'card' },
    h('h3', null, dot, s.title, ' ', Badge(s.kind, s.kind === 'SOAP' ? 'soap' : 'rest')),
    h('div', { class: 'muted' }, s.role + ' • ', status),
    h('p', null, s.description),
    h('div', null, s.resources.map((r) => h('code', { style: { display: 'inline-block', margin: '2px' } }, r))),
    h('p', { class: 'muted ltr' }, s.baseUrl),
    s.wsdl ? h('div', { class: 'btns' }, Button({ label: 'کاوشگر WSDL', kind: 'ghost', onClick: () => { location.hash = '#/wsdl'; } })) : null);
}

export function ServicesView() {
  const cardsBox = h('div');
  const traceBox = h('div');

  /** آخرین ردیابی (از پیش‌فاکتور یا سفارش) */
  function drawTrace() {
    const t = trace.get();
    mount(traceBox, h('div', { class: 'card' }, h('h3', null, '🔎 آخرین همکاری سرویس‌ها'),
      t.list.length ? h('div', null, h('p', { class: 'muted' }, t.kind + ' — سرویس سفارش این سرویس‌ها را به‌ترتیب صدا زد:'), TraceList(t.list))
                    : h('p', { class: 'muted' }, 'هنوز فراخوانی ثبت نشده؛ یک کالا به سبد اضافه کنید و شهر را انتخاب کنید تا همکاری سرویس‌ها اینجا دیده شود.')));
  }
  const unsub = trace.subscribe(drawTrace);
  drawTrace();

  async function load() {
    mount(cardsBox, Skeletons(4));
    try {
      const r = await registryApi.services();
      mount(cardsBox, h('div', { class: 'grid wide' }, r.services.map(ServiceCard)));
    } catch (e) {
      mount(cardsBox, EmptyState({ icon: '⚠️', title: 'دریافت رجیستری ممکن نشد', text: e.message, action: Button({ label: 'تلاش دوباره', onClick: load }) }));
    }
  }
  load();

  const root = h('section', { class: 'stack' },
    h('h2', { class: 'view-title' }, '🧩 نقشه‌ی سرویس‌ها'),
    h('div', { class: 'card' },
      h('div', { class: 'flow' },
        h('div', { class: 'node' }, h('b', null, 'مرورگر (SPA)'), 'فقط با سرویس سفارش حرف می‌زند'), h('span', { class: 'arrow' }, '⇄'),
        h('div', { class: 'node' }, h('b', null, 'سرویس سفارش'), Badge('REST', 'rest'), h('br'), 'هماهنگ‌کننده'), h('span', { class: 'arrow' }, '⇉'),
        h('div', { class: 'stack' },
          h('div', { class: 'node' }, h('b', null, 'کاتالوگ'), Badge('REST', 'rest')),
          h('div', { class: 'node' }, h('b', null, 'قیمت‌گذاری'), Badge('SOAP + WSDL', 'soap')),
          h('div', { class: 'node' }, h('b', null, 'ارسال'), Badge('REST', 'rest')))),
      h('p', { class: 'muted' }, 'سه سرویس پایین همدیگر را نمی‌شناسند؛ فقط سرویس سفارش آن‌ها را ترکیب می‌کند (Orchestration).')),
    cardsBox, traceBox);
  root.__cleanup = unsub;
  return root;
}
