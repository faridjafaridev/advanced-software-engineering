/**
 * views/wsdl.js — کاوشگر WSDL: سرویس SOAP را از روی قرارداد (WSDL) کشف و صدا می‌زند
 * -----------------------------------------------------------------
 * ۱) فایل WSDL را می‌خوانیم (GET api/pricing/?wsdl)     ۲) با parseWsdl عملیات و فیلدهای آن‌ها را بیرون می‌کشیم
 * ۳) برای هر عملیات «خودکار» فرم می‌سازیم                ۴) پاکت SOAP می‌سازیم، می‌فرستیم و پاسخ را نشان می‌دهیم
 * یعنی مصرف‌کننده فقط به «قرارداد» وابسته است، نه به کد سرویس.
 */
import { h, mount } from '../core/dom.js';
import { parseWsdl } from '../core/wsdl.js';
import { SoapClient, prettyXml } from '../core/soap.js';
import { pricingApi } from '../services/api.js';
import { Badge, Banner, Button, CodeBlock, EmptyState, KeyValue, Skeletons } from '../ui/components.js';

const NUMERIC = ['int', 'long', 'integer', 'short', 'decimal', 'double', 'float'];
const EXAMPLES = { subtotal: '5000000', couponCode: 'SAE10' };   // مقدار نمونه‌ی فرم

export function WsdlView() {
  const box = h('div');
  let model = null, current = null;

  /** آدرس سرویس داخل WSDL کامل است (https://دامنه/…)؛ برای جلوگیری از ناهماهنگی http/https همان مسیر را روی دامنه‌ی فعلی صدا می‌زنیم */
  const sameOrigin = (endpoint) => {
    const u = new URL(endpoint, location.href);
    return u.origin === location.origin ? u.href : location.origin + u.pathname;
  };

  function drawOperation(op, resultBox) {
    // فرم ساخته‌شده از روی ورودی‌های عملیات در WSDL
    const inputs = {};
    const fields = op.input.map((f) => {
      const input = h('input', { class: 'ltr', type: NUMERIC.includes(f.type) ? 'number' : 'text', value: EXAMPLES[f.name] || '' });
      inputs[f.name] = input;
      return h('div', null, h('label', null, f.name + ' ', h('span', { class: 'muted' }, '(' + f.type + (f.required ? '' : '، اختیاری') + ')')), input);
    });

    const run = async () => {
      const values = {};
      op.input.forEach((f) => {
        const v = inputs[f.name].value.trim();
        if (v !== '' || f.required) values[f.name] = v;       // فیلد اختیاریِ خالی در پاکت نمی‌آید
      });
      mount(resultBox, h('div', { class: 'muted' }, 'در حال فراخوانی…'));
      const r = await new SoapClient(sameOrigin(model.endpoint), model.namespace).call(op.name, values);
      mount(resultBox,
        r.fault ? Banner('bad', '⚠️ SOAP Fault: ', r.fault.message)
          : r.error ? Banner('bad', r.error)
          : Banner('ok', '✅ پاسخ دریافت شد (HTTP ' + r.status + ' • ' + r.ms + ' ms)'),
        r.fields ? KeyValue(Object.entries(r.fields).map(([k, v]) => [k, v])) : null,
        h('div', { class: 'row' },
          h('div', null, h('h3', null, 'پاکت درخواست'), CodeBlock(prettyXml(r.requestXml))),
          h('div', null, h('h3', null, 'پاکت پاسخ'), CodeBlock(prettyXml(r.responseXml || '')))));
    };

    return h('div', { class: 'stack' },
      h('p', null, op.documentation),
      h('p', { class: 'muted' }, 'SOAPAction: ', h('code', null, op.soapAction)),
      h('div', { class: op.input.length ? 'row' : '' }, fields),
      h('div', { class: 'btns' }, Button({ label: 'فراخوانی ' + op.name, icon: '▶', onClick: run })),
      resultBox);
  }

  function draw() {
    const opTabs = h('div', { class: 'chips-filter' });
    const panel = h('div', { class: 'card' });
    const resultBox = h('div');
    const show = (op) => {
      current = op;
      mount(opTabs, model.operations.map((o) => h('button', { class: 'chip-btn' + (o === current ? ' active' : ''), onClick: () => show(o) }, o.name)));
      mount(panel, drawOperation(op, h('div')));
    };
    show(model.operations[0]);

    mount(box, h('div', { class: 'stack' },
      h('div', { class: 'card' }, h('h3', null, 'قرارداد سرویس (از WSDL خوانده شد)'),
        KeyValue([['نام سرویس', model.name], ['فضای نام', h('code', null, model.namespace)], ['آدرس سرویس', h('code', null, model.endpoint)],
                  ['تعداد عملیات', String(model.operations.length)]]),
        h('div', { class: 'btns' }, h('a', { class: 'ghost', href: pricingApi.wsdlUrl, target: '_blank', rel: 'noopener' }, 'باز کردن فایل WSDL'))),
      h('div', null, h('h3', null, 'عملیات‌ها'), opTabs),
      panel,
      h('details', { class: 'card' }, h('summary', null, 'متن خام WSDL'), CodeBlock(model.raw))));
  }

  async function load() {
    mount(box, Skeletons(2));
    try {
      const raw = await pricingApi.wsdl();
      model = parseWsdl(raw); model.raw = raw;
      draw();
    } catch (e) {
      mount(box, EmptyState({ icon: '⚠️', title: 'خواندن WSDL ممکن نشد', text: e.message, action: Button({ label: 'تلاش دوباره', onClick: load }) }));
    }
  }
  load();

  return h('section', { class: 'stack' },
    h('h2', { class: 'view-title' }, '📜 کاوشگر WSDL ', Badge('SOAP', 'soap')),
    Banner('info', 'WSDL یک سند XML است که قرارداد سرویس SOAP را توصیف می‌کند. این صفحه همه‌چیز را از همان سند می‌خواند و فرم‌ها را خودکار می‌سازد.'),
    box);
}
