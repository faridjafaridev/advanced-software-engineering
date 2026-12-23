/**
 * common.js — کدهای مشترک همه‌ی صفحه‌ها: منو، پاورقی، کلید API مرورگر، پیام کوتاه، توابع کمکی
 * صفحه‌ها فقط <body data-page="home"> دارند و بقیه را این فایل می‌سازد (یک‌بار نوشته، همه‌جا استفاده).
 */
(function () {
  'use strict';
  const { LinkShort, LinkShortError } = window.LinkShortSDK;
  const KEY_STORE = 'ls.apiKey';
  const root = document.body.dataset.root || '';          // در صفحه‌های داخل docs مقدار ../ است

  /** ساخت عنصر: el('a', {href:'#'}, 'متن') — متن‌ها با createTextNode گذاشته می‌شوند (ضد XSS) */
  function el(tag, attrs, ...children) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v === null || v === undefined || v === false) continue;
      if (k.startsWith('on')) e.addEventListener(k.slice(2).toLowerCase(), v);
      else if (k === 'class') e.className = v;
      else if (k in e && k !== 'list') e[k] = v;
      else e.setAttribute(k, v);
    }
    for (const c of children.flat(Infinity)) {
      if (c === null || c === undefined || c === false) continue;
      e.appendChild(c instanceof Node ? c : document.createTextNode(String(c)));
    }
    return e;
  }

  const LS = {
    el, LinkShortError,
    baseUrl: () => new URL(root + 'api/v1', location.href).href,        // آدرس کامل API
    getKey: () => { try { return localStorage.getItem(KEY_STORE) || ''; } catch (e) { return ''; } },
    setKey: (k) => { try { localStorage.setItem(KEY_STORE, k); } catch (e) { /* مهم نیست */ } },
    client: () => new LinkShort({ baseUrl: root + 'api/v1', apiKey: LS.getKey() }),

    /** اگر مرورگر کلید ندارد، یک کلید جدید می‌گیرد (همان POST /keys که برای همه‌ی توسعه‌دهنده‌هاست) */
    async ensureClient() {
      if (!LS.getKey()) {
        const k = await new LinkShort({ baseUrl: root + 'api/v1' }).createKey('کاربر وب');
        LS.setKey(k.api_key);
      }
      return LS.client();
    },

    fmtDate(iso) {
      if (!iso) return '—';
      const d = new Date(iso);
      return isNaN(d) ? iso : d.toLocaleDateString('fa-IR') + ' ' + d.toLocaleTimeString('fa-IR', { hour: '2-digit', minute: '2-digit' });
    },
    num: (n) => Number(n).toLocaleString('fa-IR'),

    toast(msg) {
      const t = document.getElementById('toast');
      t.textContent = msg; t.classList.add('show');
      setTimeout(() => t.classList.remove('show'), 1800);
    },
    async copy(text) {
      try { await navigator.clipboard.writeText(text); LS.toast('کپی شد'); } catch (e) { LS.toast('کپی نشد'); }
    },
    /** پیام خطا برای کاربر (اگر خطای فیلد داشت، پیام فیلدها هم اضافه می‌شود) */
    errorText(e) {
      if (!(e instanceof LinkShortError)) return 'خطای ناشناخته';
      const d = e.details ? ' — ' + Object.values(e.details).join('، ') : '';
      return e.message + d;
    },
  };
  window.LS = LS;

  document.addEventListener('DOMContentLoaded', () => {
    const page = document.body.dataset.page;
    const links = [['home', 'کوتاه‌کننده', 'index.html'], ['dev', 'توسعه‌دهندگان', 'developers.html'], ['docs', 'مستندات', 'docs/index.html'], ['tests', 'تست API', 'docs/tests.html']];
    document.body.prepend(el('header', { class: 'top' }, el('div', { class: 'wrap' },
      el('a', { class: 'brand', href: root + 'index.html' }, 'ShortLink'),
      links.map(([k, t, h]) => el('a', { class: 'l' + (k === page ? ' on' : ''), href: root + h }, t)))));
    document.body.appendChild(el('footer', null, el('div', { class: 'wrap' },
      'ShortLink — سرویس نمونه‌ی درس مهندسی نرم‌افزار پیشرفته • سید علی ابراهیمی • استاد مجید ابوطالبی • دانشگاه آزاد اسلامی واحد ساری')));
    document.body.appendChild(el('div', { id: 'toast' }));
  });
})();
