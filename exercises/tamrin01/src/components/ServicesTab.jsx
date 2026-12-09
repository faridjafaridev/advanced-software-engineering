/**
 * ServicesTab — تب «سرویس‌ها»: جستجو + شبکه‌ی کارت‌ها + تاریخچه
 * وضعیت‌های بارگذاری (Loading / Error / Empty) همه‌جا رعایت شده تا کاربر هیچ‌وقت صفحه‌ی خالی نبیند.
 * Props: registry (خروجی useAsync)، settings، history، onRun، onClearHistory
 */
const { useState } = React;
import ServiceCard from './ServiceCard.jsx';
import History from './History.jsx';

/** اسکلت بارگذاری (Skeleton): تا داده برسد، کارت‌های خاکستریِ متحرک نشان می‌دهیم */
function Skeletons() {
  return (
    <div className="grid">
      {[1, 2, 3].map(i => <div key={i} className="card skeleton"><i></i><i></i><i></i></div>)}
    </div>
  );
}

export default function ServicesTab({ registry, settings, history, onRun, onClearHistory }) {
  const [query, setQuery] = useState('');

  if (registry.loading) return <Skeletons />;
  if (registry.error) {
    return (
      <div className="card empty">
        <p>⚠️ دریافت لیست سرویس‌ها ناموفق بود: {registry.error}</p>
        <button className="btn" onClick={registry.retry}>تلاش دوباره</button>
      </div>
    );
  }

  // فیلتر بر اساس نام، عنوان یا توضیح (حروف کوچک/بزرگ مهم نیست)
  const q = query.trim().toLowerCase();
  const list = registry.data.services.filter(s =>
    !q || (s.name + ' ' + s.title + ' ' + s.description).toLowerCase().includes(q));

  return (
    <>
      <div className="toolbar">
        <input className="search" type="search" placeholder="🔎 جستجوی سرویس…" value={query}
               onChange={e => setQuery(e.target.value)} aria-label="جستجوی سرویس" />
        <span className="muted">{list.length} از {registry.data.services.length} سرویس</span>
      </div>

      {list.length === 0 ? (
        <div className="card empty">سرویسی با این عبارت پیدا نشد.</div>
      ) : (
        <div className="grid">
          {/* همان یک کامپوننت برای همه‌ی سرویس‌ها؛ key به React کمک می‌کند هر کارت را درست ردیابی کند */}
          {list.map(s => <ServiceCard key={s.name} service={s} settings={settings} onRun={onRun} />)}
        </div>
      )}

      <History items={history} onClear={onClearHistory} />
    </>
  );
}
