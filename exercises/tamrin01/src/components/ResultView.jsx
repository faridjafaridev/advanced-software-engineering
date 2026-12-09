/**
 * ResultView — نمایش نتیجه‌ی اجرای یک سرویس
 * دو نما دارد: «خلاصه» (فارسی و خوانا) و «JSON» (پاسخ خام).
 * Props: result = {ok, data, error, meta, status, ms, remaining, raw, curl}
 */
const { useState } = React;
import { FIELD_LABELS, COPYABLE } from '../constants.js';

/** نمایش یک مقدار؛ بسته به نوع آن (بولین، شیء تو در تو، متن) */
function Value({ name, value }) {
  if (typeof value === 'boolean') {
    return <span className={'pill ' + (value ? 'ok' : 'bad')}>{value ? '✓ بله' : '✗ خیر'}</span>;
  }
  if (value !== null && typeof value === 'object') {
    // شیء تو در تو (مثلاً نتیجه‌ی card داخل invoice): دوباره با همان کامپوننت Summary نمایش می‌دهیم (بازگشتی)
    return <div className="nested"><Summary data={value} /></div>;
  }
  return (
    <span className="val">
      {String(value)}
      {COPYABLE.includes(name) && (
        <button className="ghost mini" onClick={() => copyText(String(value))} title="کپی">📋</button>
      )}
    </span>
  );
}

/** نمای خلاصه: لیست «برچسب: مقدار» + بنر سبز/قرمز برای سرویس‌های اعتبارسنجی */
function Summary({ data }) {
  const entries = Object.entries(data || {});
  const hasValid = data && typeof data.valid === 'boolean';
  return (
    <div>
      {hasValid && (
        <div className={'banner ' + (data.valid ? 'ok' : 'bad')}>
          {data.valid ? '✓ معتبر است' : '✗ معتبر نیست'}
        </div>
      )}
      <dl className="kv">
        {entries.map(([k, v]) => (
          <div className="kv-row" key={k}>
            <dt>{FIELD_LABELS[k] || k}</dt>
            <dd><Value name={k} value={v} /></dd>
          </div>
        ))}
      </dl>
    </div>
  );
}

export default function ResultView({ result }) {
  const [view, setView] = useState('summary');   // summary | json
  return (
    <div className="result">
      {/* نوار اطلاعات: کد وضعیت HTTP، زمان پاسخ، سهمیه‌ی باقی‌مانده */}
      <div className="meta">
        <span className={'badge ' + (result.ok ? 'ok' : 'bad')}>HTTP {result.status}</span>
        <span className="muted">{result.ms} ms</span>
        {result.remaining !== null && <span className="muted">سهمیه‌ی باقی‌مانده: {result.remaining}</span>}
        <span className="seg">
          <button className={view === 'summary' ? 'on' : ''} onClick={() => setView('summary')}>خلاصه</button>
          <button className={view === 'json' ? 'on' : ''} onClick={() => setView('json')}>JSON</button>
        </span>
      </div>

      {view === 'json' ? (
        <pre>{result.raw}</pre>
      ) : result.ok ? (
        <Summary data={result.data} />
      ) : (
        <div className="banner bad">⚠️ {String(result.error)}</div>
      )}

      <div className="actions">
        <button className="ghost" onClick={() => copyText(result.raw)}>کپی JSON</button>
        <button className="ghost" onClick={() => copyText(result.curl)}>کپی cURL</button>
      </div>
    </div>
  );
}
