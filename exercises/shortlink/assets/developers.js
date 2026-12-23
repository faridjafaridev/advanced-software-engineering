/**
 * developers.js — صفحه‌ی توسعه‌دهندگان: دریافت کلید API، نمایش کلید فعلی و نمونه‌کدهای آماده
 */
(function () {
  'use strict';
  const { el, copy, fmtDate, num, errorText } = window.LS;
  const $ = (id) => document.getElementById(id);

  /** نمونه‌کدها؛ KEY و BASE با مقدار واقعی جایگزین می‌شوند */
  const SNIPPETS = {
    curl: (k, b) => `curl -X POST ${b}/links \\\n  -H "Authorization: Bearer ${k}" \\\n  -H "Content-Type: application/json" \\\n  -d '{"url": "https://example.com/long/page"}'`,
    JavaScript: (k, b) => `const res = await fetch('${b}/links', {\n  method: 'POST',\n  headers: { 'Authorization': 'Bearer ${k}', 'Content-Type': 'application/json' },\n  body: JSON.stringify({ url: 'https://example.com/long/page' })\n});\nconst link = await res.json();\nconsole.log(link.short_url);`,
    PHP: (k, b) => `<?php\n$ch = curl_init('${b}/links');\ncurl_setopt_array($ch, [\n  CURLOPT_POST => true,\n  CURLOPT_RETURNTRANSFER => true,\n  CURLOPT_HTTPHEADER => ['Authorization: Bearer ${k}', 'Content-Type: application/json'],\n  CURLOPT_POSTFIELDS => json_encode(['url' => 'https://example.com/long/page']),\n]);\n$link = json_decode(curl_exec($ch), true);\necho $link['short_url'];`,
    Python: (k, b) => `import requests\n\nr = requests.post('${b}/links',\n    headers={'Authorization': 'Bearer ${k}'},\n    json={'url': 'https://example.com/long/page'})\nprint(r.json()['short_url'])`,
  };
  let lang = 'curl';

  function drawSnippet() {
    const key = window.LS.getKey() || 'YOUR_API_KEY';
    $('snippet').textContent = SNIPPETS[lang](key, window.LS.baseUrl());
    $('tabs').replaceChildren(...Object.keys(SNIPPETS).map((n) =>
      el('button', { class: n === lang ? 'on' : '', onClick: () => { lang = n; drawSnippet(); } }, n)),
      el('button', { class: 'small', style: 'margin-right:auto', onClick: () => copy($('snippet').textContent) }, 'کپی'));
  }

  /** نمایش کلید فعلی مرورگر و مصرف آن (GET /me) */
  async function drawCurrent() {
    const key = window.LS.getKey();
    if (!key) { $('current').replaceChildren(el('p', { class: 'muted' }, 'این مرورگر هنوز کلیدی ندارد؛ با فرم زیر بگیرید (یا صفحه‌ی اصلی را باز کنید تا خودکار ساخته شود).')); return; }
    try {
      const me = await window.LS.client().me();
      $('limit').textContent = num(me.limits.requests_per_minute);
      $('current').replaceChildren(el('div', { class: 'notice' },
        'کلید فعلی این مرورگر: ', el('code', null, me.key_prefix + '…'), ' • نام: ', me.name, ' • ساخته‌شده: ', fmtDate(me.created_at),
        ' • تعداد لینک: ', num(me.usage.links), ' از ', num(me.limits.max_links)));
    } catch (e) { $('current').replaceChildren(el('div', { class: 'notice bad' }, errorText(e))); }
  }

  $('keyForm').addEventListener('submit', async (ev) => {
    ev.preventDefault();
    document.querySelectorAll('.err').forEach((e) => { e.textContent = ''; });
    $('keyResult').replaceChildren(); $('makeKey').disabled = true;
    try {
      const k = await new window.LinkShortSDK.LinkShort({ baseUrl: window.LS.baseUrl() }).createKey($('name').value.trim(), $('email').value.trim());
      window.LS.setKey(k.api_key);        // کلید جدید برای همین مرورگر هم فعال می‌شود
      $('keyResult').replaceChildren(el('div', { class: 'notice ok' },
        el('b', null, 'کلید شما: '), el('code', null, k.api_key), ' ', el('button', { class: 'small', onClick: () => copy(k.api_key) }, 'کپی'),
        el('div', { class: 'muted' }, k.note + ' (کلید قبلی این مرورگر دیگر استفاده نمی‌شود؛ لینک‌های قبلی با آن کلید باقی می‌مانند.)')));
      drawCurrent(); drawSnippet();
    } catch (e) {
      if (e.details) Object.entries(e.details).forEach(([f, m]) => { if ($('err-' + f)) $('err-' + f).textContent = m; });
      else $('keyResult').replaceChildren(el('div', { class: 'notice bad' }, errorText(e)));
    }
    $('makeKey').disabled = false;
  });

  drawCurrent(); drawSnippet();
})();
