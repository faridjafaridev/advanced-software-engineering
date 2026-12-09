/**
 * Hero — بخش رنگی بالای صفحه (عنوان + آمار کوتاه)
 * Props: count = تعداد سرویس‌ها (اگر هنوز بارگذاری نشده، null)
 */
export default function Hero({ count, version }) {
  return (
    <header className="hero">
      <div className="container">
        <h1>سرویس ابزارهای فارسی</h1>
        <p>
          کد ملی، تبدیل تاریخ، عدد به حروف، کارت، شبا و فاکتور — همه به‌صورت سرویس‌های مستقل با یک API یکسان.
          این صفحه با <b>React</b> ساخته شده و لیست سرویس‌ها را خودش از API «کشف» می‌کند.
        </p>
        <div className="chips">
          {count !== null && <span className="chip">{count} سرویس</span>}
          <span className="chip">API نسخه ۱ و ۲</span>
          <span className="chip">React 18</span>
          {version && <span className="chip">نسخه {version}</span>}
        </div>
      </div>
    </header>
  );
}
