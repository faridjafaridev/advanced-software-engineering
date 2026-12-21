/**
 * core/dom.js — ساخت عناصر صفحه با تابع h() (شبیه JSX ولی بدون نیاز به ابزار build)
 * -----------------------------------------------------------------
 * چرا h() و نه innerHTML؟  متن‌ها همیشه با createTextNode گذاشته می‌شوند، پس داده‌ی سرور
 * (مثلاً نام کالا) هرگز به‌عنوان HTML تفسیر نمی‌شود و حمله‌ی XSS ممکن نیست.
 *
 * مثال:  h('button', { class: 'btn', onClick: save }, 'ذخیره')
 */
export function h(tag, attrs, ...children) {
  const el = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs || {})) {
    if (value === null || value === undefined || value === false) continue;
    if (key.startsWith('on') && typeof value === 'function') {
      el.addEventListener(key.slice(2).toLowerCase(), value);          // onClick → click
    } else if (key === 'class') {
      el.className = value;
    } else if (key === 'style' && typeof value === 'object') {
      Object.assign(el.style, value);
    } else if (key === 'for') {
      el.htmlFor = value;
    } else if (key in el && !key.startsWith('aria') && key !== 'list') {
      el[key] = value;                                                  // value، disabled، type، ...
    } else {
      el.setAttribute(key, value === true ? '' : value);
    }
  }
  append(el, children);
  return el;
}

/** افزودن فرزندان؛ آرایه‌ها صاف می‌شوند و null/false نادیده گرفته می‌شوند */
function append(el, children) {
  for (const c of children.flat(Infinity)) {
    if (c === null || c === undefined || c === false) continue;
    el.appendChild(c instanceof Node ? c : document.createTextNode(String(c)));
  }
}

/** جایگزین‌کردن کل محتوای یک عنصر */
export function mount(container, ...nodes) {
  container.replaceChildren();
  append(container, nodes);
}
