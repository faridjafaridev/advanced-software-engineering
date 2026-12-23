/**
 * stats.js — صفحه‌ی آمار یک لینک: دو درخواست به API (جزئیات لینک + آمار) و رسم نمودار میله‌ای ساده با CSS
 */
(function () {
  'use strict';
  const { el, num, fmtDate, errorText } = window.LS;
  const $ = (id) => document.getElementById(id);
  const code = new URLSearchParams(location.search).get('code');

  (async function init() {
    if (!code) { $('notice').appendChild(el('div', { class: 'notice bad' }, 'کد لینک مشخص نشده است.')); return; }
    try {
      const api = window.LS.client();
      const [link, st] = await Promise.all([api.getLink(code), api.getStats(code)]);   // دو درخواست هم‌زمان

      $('title').textContent = 'آمار لینک ' + code;
      const row = (k, v) => el('tr', null, el('th', null, k), el('td', null, v));
      $('info').append(
        row('لینک کوتاه', el('a', { href: link.short_url, class: 'ltr', target: '_blank', rel: 'noopener' }, link.short_url)),
        row('مقصد', el('span', { class: 'ltr' }, link.url)),
        row('کل کلیک‌ها', num(st.total_clicks)),
        row('آخرین کلیک', fmtDate(st.last_click_at)),
        row('تاریخ انقضا', link.expires_at ? fmtDate(link.expires_at) : 'ندارد'));

      // ارتفاع هر میله نسبت به بزرگ‌ترین مقدار
      const max = Math.max(1, ...st.daily.map((d) => d.clicks));
      $('bars').append(...st.daily.map((d) =>
        el('div', { style: 'height:' + Math.round(d.clicks / max * 100) + '%', title: d.date + ' : ' + d.clicks })));
      $('from').textContent = st.daily[0].date; $('to').textContent = st.daily[st.daily.length - 1].date;

      $('refs').append(...(st.referrers.length
        ? st.referrers.map((r) => el('tr', null, el('td', { class: 'ltr' }, r.host === 'direct' ? 'direct (مستقیم)' : r.host), el('td', { class: 'num' }, num(r.clicks))))
        : [el('tr', null, el('td', { colspan: 2, class: 'muted' }, 'هنوز کلیکی ثبت نشده است.'))]));
      $('content').hidden = false;
    } catch (e) {
      $('notice').appendChild(el('div', { class: 'notice bad' }, errorText(e)));
    }
  })();
})();
