/**
 * assets/site.js — ابزارهای مشترک همه‌ی صفحات (نوار بالا، پاورقی، تم، کپی، قالب‌بندی عدد)
 * هر صفحه فقط یک <body data-root="../" data-active="ex1"> دارد و بقیه را همین فایل می‌سازد (Reusability).
 */
(function () {
  'use strict';

  /* ---- تم روشن/تاریک: انتخاب کاربر ذخیره می‌شود ---- */
  try { const s = localStorage.getItem('theme'); if (s) document.documentElement.dataset.theme = s; } catch (e) {}
  window.toggleTheme = function () {
    const root = document.documentElement;
    const dark = (root.dataset.theme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')) === 'dark';
    root.dataset.theme = dark ? 'light' : 'dark';
    try { localStorage.setItem('theme', root.dataset.theme); } catch (e) {}
  };

  /* ---- escape امن برای نمایش متن در HTML ---- */
  window.esc = function (s) {
    return String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  };

  /* ---- نمایش عدد با جداکننده‌ی هزارگان و ارقام فارسی ---- */
  window.fa = function (n) { return Number(n).toLocaleString('fa-IR'); };

  /* ---- پیام کوتاه و کپی ---- */
  window.toast = function (msg) {
    const t = document.getElementById('toast'); if (!t) return;
    t.textContent = msg; t.classList.add('show'); setTimeout(() => t.classList.remove('show'), 1600);
  };
  window.copyText = async function (text) {
    try { await navigator.clipboard.writeText(text); toast('کپی شد ✓'); } catch (e) { toast('کپی نشد'); }
  };

  /* ---- ساخت نوار بالا و پاورقی ---- */
  document.addEventListener('DOMContentLoaded', function () {
    const root = document.body.dataset.root || './';
    const active = document.body.dataset.active || '';
    const links = [
      ['home', 'خانه', 'index.html'],
      ['ex1', 'تمرین ۱ • مولفه', 'ex1-component/demo.html'],
      ['ex2', 'تمرین ۲ • COM', 'ex2-com/index.html'],
      ['ex3', 'تمرین ۳ • سرویس‌گرا', 'ex3-soa/index.html'],
    ];
    const nav = document.createElement('nav');
    nav.className = 'nav';
    nav.innerHTML = '<div class="container"><a class="brand" href="' + root + 'index.html">🧩 تمرین‌های مهندسی نرم‌افزار پیشرفته</a>' +
      links.map(l => '<a class="link' + (l[0] === active ? ' active' : '') + '" href="' + root + l[2] + '">' + l[1] + '</a>').join('') +
      '<button class="icon-btn" onclick="toggleTheme()" title="تم روشن/تاریک" aria-label="تغییر تم">🌗</button></div>';
    document.body.prepend(nav);

    const foot = document.createElement('footer');
    foot.innerHTML = '<div class="container">تمرین‌های درس مهندسی نرم‌افزار پیشرفته<br>سید علی ابراهیمی • <a href="https://sae22.ir" target="_blank" rel="noopener">sae22.ir</a></div>';
    document.body.appendChild(foot);
    const t = document.createElement('div'); t.id = 'toast'; document.body.appendChild(t);
  });
})();
