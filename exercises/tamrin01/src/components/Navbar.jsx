/**
 * Navbar — نوار بالای صفحه: نام برنامه، تب‌ها، وضعیت سرور و دکمه‌ی تم
 * Props (ورودی‌ها):
 *   tab    : تب فعال          go : تابع تغییر تب
 *   health : وضعیت سلامت سرور (خروجی useAsync)
 */
const TABS = [
  ['services', 'سرویس‌ها', '🧩'],
  ['architecture', 'معماری', '🏗️'],
  ['changelog', 'تغییرات', '📝'],
];

export default function Navbar({ tab, go, health }) {
  // نشانگر سلامت: زرد = در حال بررسی، سبز = آنلاین، قرمز = خطا
  const state = health.loading ? '' : health.error ? 'down' : 'up';
  const label = health.loading ? 'در حال بررسی…'
              : health.error ? 'آفلاین'
              : 'آنلاین • ' + health.data.ms + ' ms';
  return (
    <nav className="nav">
      <div className="container">
        <a className="brand" href="#/services">⚙️ سرویس ابزارهای فارسی</a>
        {TABS.map(([key, text, icon]) => (
          <button key={key} className={'tab' + (tab === key ? ' active' : '')} onClick={() => go(key)}>
            {icon} {text}
          </button>
        ))}
        <a className="tab" href="api.php?action=openapi" target="_blank" rel="noopener">OpenAPI</a>
        <span className="health" title="وضعیت سرور"><span className={'dot ' + state}></span>{label}</span>
        <button className="icon-btn" onClick={() => toggleTheme()} title="تم روشن/تاریک" aria-label="تغییر تم">🌗</button>
      </div>
    </nav>
  );
}
