/**
 * Changelog — تب «تغییرات»: تاریخچه‌ی نسخه‌ها
 * داده از API می‌آید (api.php?action=changelog) و منبعش فایل lib/changelog.php است؛
 * یعنی برای ثبت تغییر جدید، فقط همان فایل PHP را ویرایش می‌کنی.
 */
import { useAsync } from '../hooks.js';
import { fetchSystem } from '../api.js';

export default function Changelog() {
  const log = useAsync(() => fetchSystem('changelog'), []);
  if (log.loading) return <div className="card skeleton"><i></i><i></i><i></i></div>;
  if (log.error) {
    return (
      <div className="card empty">
        <p>⚠️ {log.error}</p>
        <button className="btn" onClick={log.retry}>تلاش دوباره</button>
      </div>
    );
  }
  return (
    <div className="timeline">
      {log.data.map(rel => (
        <div className="release" key={rel.version}>
          <h3>نسخه {rel.version} — {rel.title}</h3>
          <ul>{rel.items.map((it, i) => <li key={i}>{it}</li>)}</ul>
        </div>
      ))}
    </div>
  );
}
