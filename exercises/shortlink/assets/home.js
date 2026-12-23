/**
 * home.js — صفحه‌ی اصلی: ساخت لینک + فهرست «لینک‌های من»
 * همه‌ی ارتباط با سرور از طریق SDK (assets/linkshort-sdk.js) انجام می‌شود؛ این فایل فقط فرم و جدول را مدیریت می‌کند.
 */
(function () {
  'use strict';
  const { el, num, fmtDate, copy, toast, errorText } = window.LS;
  const $ = (id) => document.getElementById(id);
  const PAGE = 20;                      // تعداد ردیف در هر بار بارگذاری
  let api = null;                       // نمونه‌ی SDK (بعد از آماده‌شدن کلید)
  let loaded = 0, total = 0;

  /** پاک‌کردن پیام‌های خطای زیر فیلدها */
  const clearErrors = () => document.querySelectorAll('.err').forEach((e) => { e.textContent = ''; });

  /** یک ردیف جدول برای یک لینک */
  function row(link) {
    const short = el('a', { href: link.short_url, target: '_blank', rel: 'noopener', class: 'ltr' }, link.short_url.replace(/^https?:\/\//, ''));
    const target = el('span', { class: 'ltr', title: link.url }, link.url.length > 42 ? link.url.slice(0, 42) + '…' : link.url);
    const tr = el('tr', null,
      el('td', null, short), el('td', null, target), el('td', { class: 'num' }, num(link.clicks)),
      el('td', null, fmtDate(link.created_at)), el('td', null, link.expires_at ? fmtDate(link.expires_at) : '—'),
      el('td', null,
        el('button', { class: 'small', onClick: () => copy(link.short_url) }, 'کپی'), ' ',
        el('a', { class: 'btn small', href: 'stats.html?code=' + encodeURIComponent(link.code) }, 'آمار'), ' ',
        el('button', { class: 'small danger', onClick: () => remove(link, tr) }, 'حذف')));
    return tr;
  }

  async function remove(link, tr) {
    if (!confirm('این لینک حذف شود؟ لینک کوتاه دیگر کار نخواهد کرد.')) return;
    try { await api.deleteLink(link.code); tr.remove(); total--; loaded--; draw(); toast('حذف شد'); }
    catch (e) { toast(errorText(e)); }
  }

  /** نمایش یا پنهان‌کردن دکمه‌ها و پیام «خالی» */
  function draw() {
    $('empty').hidden = total > 0;
    $('more').hidden = loaded >= total;
    $('csv').hidden = total === 0;
  }

  async function loadMore(reset) {
    if (reset) { $('rows').replaceChildren(); loaded = 0; }
    const page = await api.listLinks({ limit: PAGE, offset: loaded });
    total = page.total; loaded += page.items.length;
    page.items.forEach((l) => $('rows').appendChild(row(l)));
    draw();
  }

  // ---------- ساخت لینک ----------
  $('form').addEventListener('submit', async (ev) => {
    ev.preventDefault();
    clearErrors(); $('notice').replaceChildren(); $('result').replaceChildren();
    $('submit').disabled = true;
    try {
      const input = { url: $('url').value.trim() };
      if ($('alias').value.trim()) input.alias = $('alias').value.trim();
      if ($('ttl').value) input.expires_in_days = Number($('ttl').value);
      const link = await api.createLink(input);

      $('result').replaceChildren(el('div', { class: 'notice ok' },
        'لینک کوتاه شما: ', el('a', { href: link.short_url, class: 'ltr', target: '_blank', rel: 'noopener' }, link.short_url), ' ',
        el('button', { class: 'small', onClick: () => copy(link.short_url) }, 'کپی')));
      $('url').value = ''; $('alias').value = '';
      await loadMore(true);
    } catch (e) {
      // خطای فیلد (422) زیر همان فیلد نشان داده می‌شود؛ بقیه‌ی خطاها بالای فرم
      if (e.details && Object.keys(e.details).some((k) => $('err-' + k))) {
        Object.entries(e.details).forEach(([k, msg]) => { if ($('err-' + k)) $('err-' + k).textContent = msg; });
      } else {
        $('notice').replaceChildren(el('div', { class: 'notice bad' }, errorText(e)));
      }
    }
    $('submit').disabled = false;
  });

  $('more').addEventListener('click', () => loadMore(false));

  /** خروجی CSV: همه‌ی لینک‌ها را از API می‌خواند و فایل می‌سازد (BOM برای نمایش درست فارسی در Excel) */
  $('csv').addEventListener('click', async () => {
    const all = await api.listAll();
    const q = (s) => '"' + String(s === null ? '' : s).replace(/"/g, '""') + '"';
    const lines = [['code', 'short_url', 'url', 'clicks', 'created_at', 'expires_at'].join(',')]
      .concat(all.map((l) => [l.code, l.short_url, l.url, l.clicks, l.created_at, l.expires_at].map(q).join(',')));
    const blob = new Blob(['\ufeff' + lines.join('\n')], { type: 'text/csv;charset=utf-8' });
    const a = el('a', { href: URL.createObjectURL(blob), download: 'links.csv' });
    a.click(); URL.revokeObjectURL(a.href);
  });

  // ---------- شروع ----------
  (async function init() {
    try {
      const hadKey = !!window.LS.getKey();
      api = await window.LS.ensureClient();
      $('keyNote').textContent = hadKey ? '' : 'برای این مرورگر یک کلید API ساخته شد؛ لینک‌های شما با همین کلید ذخیره می‌شوند (جزئیات در صفحه‌ی توسعه‌دهندگان).';
      await loadMore(true);
    } catch (e) {
      $('notice').replaceChildren(el('div', { class: 'notice bad' }, errorText(e)));
    }
  })();
})();
