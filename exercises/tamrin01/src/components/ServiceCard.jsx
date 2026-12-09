/**
 * ServiceCard — کارت «یک سرویس»: فرم ورودی + دکمه‌ی اجرا + نتیجه
 * ----------------------------------------------------------------
 * مهم‌ترین نمونه‌ی Reusability در React: فقط «یک» کامپوننت داریم و برای هر شش سرویس
 * از همین استفاده می‌شود. فرق سرویس‌ها فقط در props (ورودی) است، نه در کد.
 *
 * Props:
 *   service  : مشخصات سرویس از رجیستری {name, title, description, icon, min_version, params}
 *   settings : تنظیمات مشترک {version, key}
 *   onRun    : تابعی که بعد از هر اجرا صدا زده می‌شود (برای ثبت در تاریخچه)
 */
const { useState } = React;
import { api, normalize } from '../api.js';
import { PARAM_LABELS, PARAM_OPTIONS } from '../constants.js';
import ResultView from './ResultView.jsx';

/** مقادیر اولیه‌ی فرم: همان «نمونه»هایی که رجیستری برای هر پارامتر داده */
function initialValues(service) {
  const v = {};
  service.params.forEach(p => { v[p.name] = p.example; });
  return v;
}

export default function ServiceCard({ service, settings, onRun }) {
  // ---- state های محلی همین کارت ----
  const [values, setValues] = useState(() => initialValues(service)); // مقدار فیلدها
  const [errors, setErrors] = useState({});                           // فیلدهای خالیِ ضروری
  const [loading, setLoading] = useState(false);                      // در حال اجرا؟
  const [result, setResult] = useState(null);                         // آخرین نتیجه

  const composite = service.name === 'invoice';          // سرویس ترکیبی (از سرویس‌های دیگر استفاده می‌کند)
  const unavailable = settings.version < service.min_version;   // در نسخه‌ی انتخابی وجود ندارد؟

  /** تغییر مقدار یک فیلد (و پاک‌کردن خطای همان فیلد) */
  const setValue = (name, val) => {
    setValues(v => ({ ...v, [name]: val }));
    if (errors[name]) setErrors(e => ({ ...e, [name]: false }));
  };

  /** اجرای سرویس: اعتبارسنجی سمت کاربر ← فراخوانی API ← نمایش نتیجه ← ثبت تاریخچه */
  async function run() {
    // ۱) فیلدهای ضروریِ خالی را پیدا کن
    const missing = {};
    service.params.forEach(p => {
      if (p.required && !String(values[p.name] ?? '').trim()) missing[p.name] = true;
    });
    setErrors(missing);
    if (Object.keys(missing).length) { toast('فیلدهای ضروری را پر کنید'); return; }

    // ۲) فقط پارامترهای پرشده ارسال می‌شوند (پارامتر اختیاریِ خالی ارسال نمی‌شود)
    const params = {};
    service.params.forEach(p => {
      const val = String(values[p.name] ?? '').trim();
      if (val !== '') params[p.name] = val;
    });
    const opts = { version: settings.version, key: settings.key.trim() };

    // ۳) فراخوانی API
    setLoading(true);
    const r = await api.call(service.name, params, opts);
    setLoading(false);

    // ۴) نمایش نتیجه + اطلاع به والد برای تاریخچه
    const n = normalize(r);
    setResult({ ...n, status: r.status, ms: r.ms, remaining: r.remaining, raw: r.text,
                curl: api.curl(service.name, params, opts) });
    onRun({ service: service.name, title: service.title, params, status: r.status, ok: n.ok, ms: r.ms, time: Date.now() });
  }

  return (
    <article className="card service">
      <h3>
        <span className="ic">{service.icon}</span>{service.title}
        <span className={'tag' + (composite ? ' composite' : '')}>
          {composite ? 'ترکیبی • ' : ''}از v{service.min_version}
        </span>
      </h3>
      <p className="muted">{service.description}</p>

      {unavailable && (
        <div className="banner warn">این سرویس در v{settings.version} وجود ندارد؛ نسخه را روی v{service.min_version} بگذارید.</div>
      )}

      {/* فرم: با زدن Enter هم اجرا می‌شود */}
      <form onSubmit={e => { e.preventDefault(); run(); }} noValidate>
        {service.params.map(p => {
          const id = service.name + '-' + p.name;       // شناسه‌ی یکتا برای اتصال label به input (دسترس‌پذیری)
          const options = PARAM_OPTIONS[p.name];        // اگر مقدار ثابت دارد → select
          return (
            <div className="field" key={p.name}>
              <label htmlFor={id}>
                {PARAM_LABELS[p.name] || p.name}
                {!p.required && <span className="muted"> (اختیاری)</span>}
              </label>
              {options ? (
                <select id={id} value={values[p.name]} onChange={e => setValue(p.name, e.target.value)}>
                  {options.map(([val, text]) => <option key={val} value={val}>{text}</option>)}
                </select>
              ) : (
                <input id={id} className={errors[p.name] ? 'invalid' : ''} value={values[p.name]}
                       inputMode={p.type === 'integer' ? 'numeric' : 'text'}
                       placeholder={p.required ? '' : 'اختیاری'}
                       onChange={e => setValue(p.name, e.target.value)} />
              )}
              {errors[p.name] && <small className="err">این فیلد ضروری است</small>}
            </div>
          );
        })}
        <div className="card-actions">
          <button type="submit" className="btn" disabled={loading}>
            {loading ? <><span className="spinner"></span> در حال اجرا…</> : 'اجرا'}
          </button>
          <button type="button" className="ghost" title="بازگرداندن مقادیر نمونه"
                  onClick={() => { setValues(initialValues(service)); setErrors({}); }}>نمونه</button>
        </div>
      </form>

      {result && <ResultView result={result} />}
    </article>
  );
}
