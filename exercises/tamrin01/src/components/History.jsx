/**
 * History — تاریخچه‌ی ۱۰ درخواست آخر (در مرورگر ذخیره می‌شود)
 * Props: items = آرایه‌ی درخواست‌ها   onClear = پاک‌کردن همه
 */
export default function History({ items, onClear }) {
  if (!items.length) return null;     // تا درخواستی نباشد، چیزی نشان نمی‌دهیم
  return (
    <section className="card history">
      <div className="history-head">
        <h3>🕘 تاریخچه‌ی درخواست‌ها</h3>
        <button className="ghost" onClick={onClear}>پاک کردن</button>
      </div>
      <ul>
        {items.map((it, i) => (
          <li key={it.time + '-' + i}>
            <span className={'dot ' + (it.ok ? 'up' : 'down')}></span>
            <b>{it.title}</b>
            <code>{Object.values(it.params).join(' , ')}</code>
            <span className="muted">HTTP {it.status} • {it.ms}ms • {new Date(it.time).toLocaleTimeString('fa-IR')}</span>
          </li>
        ))}
      </ul>
    </section>
  );
}
