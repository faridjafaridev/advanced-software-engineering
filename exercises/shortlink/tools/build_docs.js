/**
 * tools/build_docs.js — تبدیل فایل‌های Markdown پوشه‌ی docs به صفحه‌ی HTML
 * اجرا:  npm i marked   سپس   node tools/build_docs.js
 * (خروجی HTML همراه پروژه هست؛ این ابزار فقط برای وقتی است که متن مستندات را ویرایش می‌کنید.)
 */
const fs = require('fs');
const path = require('path');
let marked;
try { marked = require('marked'); } catch (e) { marked = require('/opt/npm-tools/node_modules/marked'); }   // مسیر محیط ساخت

const DOCS = path.join(__dirname, '..', 'docs');
// فهرست مستندات برای نوار کناری: [نام فایل بدون پسوند، عنوان]
const PAGES = [['index', 'فهرست'], ['srs', 'نیازمندی‌ها (SRS)'], ['design', 'طراحی (SDD)'], ['api', 'مرجع API'], ['developer-guide', 'راهنمای توسعه‌دهنده'],
  ['test-plan', 'طرح و گزارش تست'], ['tests', 'اجرای تست‌ها'], ['deployment', 'استقرار'], ['policies', 'سیاست‌ها'], ['user-guide', 'راهنمای کاربر'], ['explain', 'راهنمای ارائه']];

const template = (title, nav, body) => `<!doctype html>
<html lang="fa" dir="rtl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>${title} — مستندات ShortLink</title>
  <link rel="stylesheet" href="../assets/style.css">
  <style>
    .doc{display:grid;grid-template-columns:190px 1fr;gap:28px;margin-top:20px}
    @media(max-width:760px){.doc{grid-template-columns:1fr}}
    .side{font-size:14px}.side a{display:block;padding:3px 8px;text-decoration:none;color:var(--muted);border-right:2px solid transparent}
    .side a.on{color:var(--text);border-right-color:var(--accent);font-weight:bold}
    article h1{margin-top:0}article img{max-width:100%;border:1px solid var(--line);border-radius:4px;background:#fff}
    article table{margin:10px 0}article blockquote{margin:10px 0;padding:2px 12px;border-right:3px solid var(--line);color:var(--muted)}
  </style>
</head>
<body data-page="docs" data-root="../">
<main class="wrap"><div class="doc">
<nav class="side">${nav}</nav>
<article id="doc">
${body}
</article></div></main>
<script src="../assets/linkshort-sdk.js"></script>
<script src="../assets/common.js"></script>
<script>
  // نشانی واقعی سایت را جایگزین {BASE} در نمونه‌کدها می‌کنیم
  (function () {
    var base = new URL('../', location.href).href.replace(/\\/$/, '');
    var a = document.getElementById('doc');
    a.innerHTML = a.innerHTML.split('{BASE}').join(base);
  })();
</script>
</body></html>
`;

for (const file of fs.readdirSync(DOCS).filter((f) => f.endsWith('.md'))) {
  const name = file.replace(/\.md$/, '');
  const md = fs.readFileSync(path.join(DOCS, file), 'utf8');
  const body = marked.parse(md);
  const title = (md.match(/^#\s+(.+)$/m) || [null, name])[1];
  const nav = PAGES.map(([n, t]) => `<a href="${n}.html"${n === name ? ' class="on"' : ''}>${t}</a>`).join('');
  fs.writeFileSync(path.join(DOCS, name + '.html'), template(title, nav, body));
  console.log('built', name + '.html');
}
