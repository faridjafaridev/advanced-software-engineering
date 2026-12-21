/**
 * app.js — نقطه‌ی شروع برنامه‌ی تک‌صفحه‌ای (SPA)
 * وظیفه‌ها: ۱) ساخت قالب صفحه (سربرگ، بخش معرفی، پاورقی)  ۲) مسیریابی با #  ۳) نمایش تعداد سبد  ۴) تم روشن/تاریک
 * هر «صفحه» (View) یک تابع است که یک عنصر برمی‌گرداند؛ اگر __cleanup داشته باشد هنگام ترک صفحه صدا زده می‌شود.
 */
import { h, mount } from './core/dom.js';
import { fa } from './core/format.js';
import { cart, cartActions } from './services/state.js';
import { EmptyState } from './ui/components.js';
import { CartDrawer } from './views/cart.js';
import { ShopView } from './views/shop.js';
import { OrdersView } from './views/orders.js';
import { ServicesView } from './views/services.js';
import { WsdlView } from './views/wsdl.js';
import { AboutView } from './views/about.js';

const ROUTES = { shop: ShopView, orders: OrdersView, services: ServicesView, wsdl: WsdlView, about: AboutView };
const NAV = [['shop', 'فروشگاه'], ['orders', 'سفارش‌ها'], ['services', 'سرویس‌ها'], ['wsdl', 'کاوشگر WSDL'], ['about', 'درباره‌ی پروژه']];

// ---------- تم روشن/تاریک (انتخاب کاربر ذخیره می‌شود) ----------
try { const t = localStorage.getItem('theme'); if (t) document.documentElement.dataset.theme = t; } catch (e) { /* مهم نیست */ }
function toggleTheme() {
  const root = document.documentElement;
  const dark = (root.dataset.theme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')) === 'dark';
  root.dataset.theme = dark ? 'light' : 'dark';
  try { localStorage.setItem('theme', root.dataset.theme); } catch (e) { /* مهم نیست */ }
}

// ---------- اجزای ثابت صفحه ----------
const drawer = CartDrawer();
const countBadge = h('span', { class: 'count' });
const cartBtn = h('button', { class: 'icon-btn', 'aria-label': 'سبد خرید', onClick: () => drawer.open() }, '🛒', countBadge);
const navLinks = NAV.map(([key, label]) => h('a', { href: '#/' + key, 'data-route': key }, label));
const view = h('main', { class: 'container', id: 'view' });

function drawCount() {
  const n = cartActions.count();
  countBadge.textContent = fa(n);
  countBadge.classList.toggle('hidden', n === 0);
}
cart.subscribe(drawCount);
drawCount();

const header = h('header', { class: 'header' }, h('div', { class: 'container' },
  h('a', { class: 'brand', href: '#/shop' }, '🛍️ فروشگاه سرویس‌گرا'),
  h('nav', { class: 'nav', 'aria-label': 'منوی اصلی' }, navLinks),
  cartBtn,
  h('button', { class: 'icon-btn', 'aria-label': 'تغییر تم', title: 'تم روشن/تاریک', onClick: toggleTheme }, '🌗')));

const hero = h('section', { class: 'hero' }, h('div', { class: 'container' },
  h('h1', null, 'فروشگاه آنلاین با معماری سرویس‌گرا'),
  h('p', null, 'چهار سرویس مستقل (سه REST و یک SOAP با WSDL) که با هم همکاری می‌کنند؛ این صفحه فقط یک مصرف‌کننده‌ی آن‌هاست.'),
  h('div', { class: 'chips' },
    h('span', { class: 'chip' }, 'دانشجو: سید علی ابراهیمی'), h('span', { class: 'chip' }, 'استاد: مجید ابوطالبی'),
    h('span', { class: 'chip' }, 'دانشگاه آزاد اسلامی واحد ساری'))));

const footer = h('footer', null, h('div', { class: 'container' },
  'تمرین درس مهندسی نرم‌افزار پیشرفته • سید علی ابراهیمی • استاد مجید ابوطالبی • دانشگاه آزاد اسلامی واحد ساری'));

mount(document.getElementById('app'), header, hero, view, footer);
drawer.nodes.forEach((n) => document.body.appendChild(n));

// ---------- مسیریابی با hash (دکمه‌ی Back مرورگر و لینک مستقیم کار می‌کنند) ----------
let current = null;
function route() {
  const name = location.hash.replace('#/', '');
  const key = ROUTES[name] ? name : 'shop';
  if (current && current.__cleanup) current.__cleanup();        // پاک‌سازی صفحه‌ی قبلی (اشتراک‌ها، شنونده‌ها)
  navLinks.forEach((a) => a.classList.toggle('active', a.dataset.route === key));
  try {
    current = ROUTES[key]();
  } catch (e) {
    current = EmptyState({ icon: '⚠️', title: 'خطا در نمایش صفحه', text: e.message });
  }
  mount(view, current);
  window.scrollTo(0, 0);
}
window.addEventListener('hashchange', route);
route();
