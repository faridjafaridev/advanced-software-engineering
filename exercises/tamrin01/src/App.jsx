/**
 * App — کامپوننت ریشه: state های سراسری را نگه می‌دارد و بقیه‌ی کامپوننت‌ها را کنار هم می‌چیند.
 * ----------------------------------------------------------------
 * جریان داده در React «یک‌طرفه» است: App داده را با props پایین می‌دهد و
 * کامپوننت‌های فرزند با توابعی (onRun, onChange) خبر می‌دهند که چیزی تغییر کرده.
 */
import { useLocalStorage, useAsync, useHashTab } from './hooks.js';
import { fetchSystem, fetchHealth } from './api.js';
import Navbar from './components/Navbar.jsx';
import Hero from './components/Hero.jsx';
import SettingsBar from './components/SettingsBar.jsx';
import ServicesTab from './components/ServicesTab.jsx';
import Architecture from './components/Architecture.jsx';
import Changelog from './components/Changelog.jsx';

export default function App() {
  // تب فعال (هماهنگ با آدرس #/services و ...)
  const [tab, go] = useHashTab(['services', 'architecture', 'changelog'], 'services');
  // تنظیمات و تاریخچه در مرورگر ذخیره می‌شوند
  const [settings, setSettings] = useLocalStorage('settings', { version: 2, key: '' });
  const [history, setHistory] = useLocalStorage('history', []);
  // داده‌هایی که از سرور می‌آیند: لیست سرویس‌ها (کشف سرویس) و سلامت سرور
  const registry = useAsync(() => fetchSystem('registry'), []);
  const health = useAsync(fetchHealth, []);

  /** ثبت یک درخواست در تاریخچه (فقط ۱۰ مورد آخر نگه داشته می‌شود) */
  const addHistory = (entry) => setHistory(h => [entry, ...h].slice(0, 10));

  return (
    <>
      <Navbar tab={tab} go={go} health={health} />
      <Hero count={registry.data ? registry.data.services.length : null}
            version={health.data ? health.data.version : null} />
      <main className="container">
        {tab === 'services' && <SettingsBar settings={settings} onChange={setSettings} />}
        <section className="section">
          {tab === 'services' && (
            <ServicesTab registry={registry} settings={settings} history={history}
                         onRun={addHistory} onClearHistory={() => setHistory([])} />
          )}
          {tab === 'architecture' && <Architecture />}
          {tab === 'changelog' && <Changelog />}
        </section>
      </main>
      <footer>
        <div className="container">
          {health.data && <>نسخه {health.data.version} • PHP {health.data.php} — </>}
          تمرین درس مهندسی نرم‌افزار پیشرفته<br />
          سید علی ابراهیمی • <a href="https://sae22.ir" target="_blank" rel="noopener">sae22.ir</a>
        </div>
      </footer>
    </>
  );
}
