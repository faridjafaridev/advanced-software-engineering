/**
 * docs/api.js — مرجع تعاملی API
 * این صفحه هیچ اطلاعاتی از API در خود ندارد: همه‌چیز را در لحظه از «قرارداد OpenAPI» (api/v1/openapi.json) می‌خواند.
 * یعنی مستندات و API همیشه هماهنگ‌اند؛ اگر قرارداد عوض شود، صفحه خودکار به‌روز می‌شود.
 * هر عملیات یک بخش «امتحان کن» دارد که درخواست واقعی می‌فرستد.
 */
(function () {
  'use strict';
  const { el, copy } = window.LS;
  const KEY = 'ls.apiKey';
  const app = document.getElementById('app');
  let keyInput = null;               // کادر کلید API (قبل از ساخت عملیات‌ها ساخته می‌شود)

  /** پیمایش $ref ها: '#/components/schemas/Link' ← خود schema */
  const resolve = (spec, node) => (node && node.$ref) ? node.$ref.replace('#/', '').split('/').reduce((o, k) => o[k], spec) : node;

  /** جدول ویژگی‌های یک schema */
  function schemaTable(spec, schema) {
    const s = resolve(spec, schema);
    if (!s || !s.properties) return null;
    return el('div', { class: 'scroll' }, el('table', null,
      el('thead', null, el('tr', null, el('th', null, 'فیلد'), el('th', null, 'نوع'), el('th', null, 'توضیح'))),
      el('tbody', null, Object.entries(s.properties).map(([name, p]) => {
        const req = (s.required || []).includes(name);
        const type = (resolve(spec, p).type || 'object') + (p.format ? ' (' + p.format + ')' : '') + (p.nullable ? ' | null' : '');
        return el('tr', null, el('td', null, el('code', null, name), req ? ' *' : ''), el('td', null, el('code', null, type)),
          el('td', null, (p.description || '') + (p.minLength ? ' — حداقل ' + p.minLength : '') + (p.maximum ? ' — حداکثر ' + p.maximum : '') + (p.pattern ? ' — الگو: ' + p.pattern : '')));
      }))));
  }

  /** یک عملیات (مثلاً POST /links) */
  function operation(spec, base, path, method, op) {
    const needsAuth = !(Array.isArray(op.security) && op.security.length === 0);
    const inputs = {};
    const params = (op.parameters || []).map((p) => {
      const input = el('input', { class: 'ltr', placeholder: p.example !== undefined ? String(p.example) : (p.schema.default !== undefined ? 'پیش‌فرض: ' + p.schema.default : ''), value: p.in === 'path' && p.example ? p.example : '' });
      inputs[p.name] = { p, input };
      return el('div', null, el('label', null, el('code', null, p.name), ' (' + p.in + (p.required ? '، الزامی' : '') + ') — ' + (p.description || '')), input);
    });
    const rb = op.requestBody && op.requestBody.content['application/json'];
    const bodyBox = rb ? el('textarea', { class: 'json' }, JSON.stringify(rb.example || {}, null, 2)) : null;
    const out = el('div', { class: 'out' });
    const curlPre = el('pre');

    /** ساخت نشانی و درخواست از روی مقدارهای فرم */
    function build() {
      let url = base + path; const q = new URLSearchParams();
      Object.values(inputs).forEach(({ p, input }) => {
        const v = input.value.trim();
        if (p.in === 'path') url = url.replace('{' + p.name + '}', encodeURIComponent(v || '{' + p.name + '}'));
        else if (v) q.set(p.name, v);
      });
      if ([...q].length) url += '?' + q.toString();
      const key = keyInput.value.trim();
      const headers = {};
      if (needsAuth) headers.Authorization = 'Bearer ' + (key || 'YOUR_API_KEY');
      if (bodyBox) headers['Content-Type'] = 'application/json';
      return { url, headers };
    }
    function curl() {
      const { url, headers } = build();
      const parts = ['curl -X ' + method.toUpperCase() + ' "' + url + '"'].concat(Object.entries(headers).map(([k, v]) => '  -H "' + k + ': ' + v + '"'));
      if (bodyBox) parts.push("  -d '" + bodyBox.value.replace(/\s*\n\s*/g, ' ') + "'");
      curlPre.textContent = parts.join(' \\\n');
    }

    async function send() {
      const { url, headers } = build();
      out.replaceChildren(el('p', { class: 'muted' }, 'در حال ارسال…'));
      const t0 = performance.now();
      try {
        const res = await fetch(url, { method: method.toUpperCase(), headers, body: bodyBox ? bodyBox.value : undefined });
        const text = await res.text(); let shown = text;
        try { shown = JSON.stringify(JSON.parse(text), null, 2); } catch (e) { /* JSON نیست */ }
        const rl = ['X-RateLimit-Remaining', 'Location'].map((h) => res.headers.get(h) ? h + ': ' + res.headers.get(h) : '').filter(Boolean).join('   ');
        out.replaceChildren(el('div', null, el('span', { class: 'st ' + (res.ok ? 'ok' : 'bad') }, 'HTTP ' + res.status), ' • ' + Math.round(performance.now() - t0) + ' ms', rl ? ' • ' + rl : ''),
          el('pre', null, shown || '(بدون بدنه)'));
      } catch (e) { out.replaceChildren(el('div', { class: 'notice bad' }, 'ارتباط برقرار نشد')); }
    }
    app.addEventListener('input', curl);

    const responses = Object.entries(op.responses).map(([code, r]) =>
      el('tr', null, el('td', { class: 'num' }, code), el('td', null, r.description)));

    const d = el('details', { class: 'op' },
      el('summary', null, el('span', { class: 'm ' + method.toUpperCase() }, method.toUpperCase()), el('code', null, path), el('span', { class: 'muted' }, op.summary)),
      el('div', { class: 'body' },
        op.description ? el('p', null, op.description) : null,
        el('p', { class: 'muted' }, needsAuth ? 'نیازمند کلید API' : 'بدون نیاز به کلید'),
        params.length ? el('div', null, el('h3', null, 'پارامترها'), params) : null,
        bodyBox ? el('div', null, el('h3', null, 'بدنه‌ی درخواست (JSON)'), bodyBox, schemaTable(spec, rb.schema)) : null,
        el('h3', null, 'پاسخ‌ها'), el('table', null, el('tbody', null, responses)),
        el('h3', null, 'نمونه‌ی curl'), curlPre,
        el('div', { class: 'btns' }, el('button', { class: 'primary', onClick: send }, 'امتحان کن'), ' ', el('button', { class: 'small', onClick: () => copy(curlPre.textContent) }, 'کپی curl')),
        out));
    d.addEventListener('toggle', curl);
    curl();
    return d;
  }

  (async function init() {
    let spec;
    try { spec = await (await fetch('../api/v1/openapi.json')).json(); }
    catch (e) { app.replaceChildren(el('div', { class: 'notice bad' }, 'خواندن openapi.json ممکن نشد.')); return; }
    const base = new URL(spec.servers[0].url, location.href).href.replace(/\/$/, '');

    keyInput = el('input', { id: 'apikey', class: 'ltr', placeholder: 'sk_…', value: (function () { try { return localStorage.getItem(KEY) || ''; } catch (e) { return ''; } })() });
    keyInput.addEventListener('input', () => { try { localStorage.setItem(KEY, keyInput.value.trim()); } catch (e) { /* مهم نیست */ } });

    const tags = spec.tags.map((t) => {
      const ops = [];
      Object.entries(spec.paths).forEach(([path, methods]) => Object.entries(methods).forEach(([m, op]) => { if (op.tags && op.tags[0] === t.name) ops.push(operation(spec, base, path, m, op)); }));
      return el('section', null, el('h2', null, t.name), el('p', { class: 'muted' }, t.description), ops);
    });

    app.replaceChildren(
      el('h1', null, spec.info.title + ' — مرجع API'), el('p', { class: 'muted' }, 'نسخه ' + spec.info.version + ' • نشانی پایه: ', el('code', null, base)),
      ...spec.info.description.split('\n\n').map((p) => el('p', null, p.replace(/`/g, ''))),
      el('div', { class: 'notice' }, el('label', { for: 'apikey', style: 'margin-top:0' }, 'کلید API شما (برای دکمه‌ی «امتحان کن»؛ فقط در همین مرورگر نگه‌داری می‌شود)'), keyInput,
        el('div', { class: 'muted' }, 'کلید ندارید؟ از ', el('a', { href: '../developers.html' }, 'صفحه‌ی توسعه‌دهندگان'), ' بگیرید.')),
      ...tags,
      el('h2', null, 'ساختار داده‌ها (Schemas)'),
      ...Object.entries(spec.components.schemas).filter(([n]) => n !== 'Error').map(([name, s]) => el('div', null, el('h3', null, name), schemaTable(spec, s))),
      el('h3', null, 'Error'), schemaTable(spec, spec.components.schemas.Error.properties.error));
  })();
})();
