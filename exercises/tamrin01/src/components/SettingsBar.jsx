/**
 * SettingsBar — تنظیمات مشترک همه‌ی درخواست‌ها: نسخه‌ی API و کلید API
 * این کامپوننت «کنترل‌شده» (Controlled) است: خودش state ندارد؛
 * مقدار را از والد (App) می‌گیرد و هر تغییر را با onChange به والد برمی‌گرداند.
 * Props: settings = {version, key}   onChange = تابع ثبت تنظیمات جدید
 */
export default function SettingsBar({ settings, onChange }) {
  // کپی تنظیمات قبلی + تغییر یک فیلد (React نباید state قبلی را مستقیم تغییر دهد)
  const set = (patch) => onChange({ ...settings, ...patch });
  return (
    <section className="card pull" aria-label="تنظیمات درخواست">
      <div className="row">
        <div>
          <label htmlFor="ver">نسخه‌ی API</label>
          <select id="ver" value={settings.version} onChange={e => set({ version: Number(e.target.value) })}>
            <option value={2}>v2 — خروجی استاندارد (با meta)</option>
            <option value={1}>v1 — خروجی ساده</option>
          </select>
        </div>
        <div>
          <label htmlFor="key">کلید API (اختیاری)</label>
          <input id="key" placeholder="demo-key-123" value={settings.key} onChange={e => set({ key: e.target.value })} />
        </div>
      </div>
    </section>
  );
}
