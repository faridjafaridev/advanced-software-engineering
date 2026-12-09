/**
 * Architecture — تب «معماری»: نمودار لایه‌ها، توضیح Reusability و مفاهیم React
 * (کامپوننت ایستا؛ برای توضیح دادن به استاد طراحی شده)
 */
export default function Architecture() {
  return (
    <div className="stack">
      <div className="card">
        <h3>🏗️ لایه‌های سیستم</h3>
        <div className="flow">
          <div className="node"><b>React (مرورگر)</b>مصرف‌کننده‌ی سرویس<br />src/*.jsx</div><span className="arrow">←</span>
          <div className="node"><b>دروازه‌ی API</b>api.php<br />امنیت • نرخ • لاگ</div><span className="arrow">←</span>
          <div className="node"><b>رجیستری</b>registry.php<br />قرارداد و کشف سرویس</div><span className="arrow">←</span>
          <div className="node"><b>منطق سرویس‌ها</b>services.php</div>
        </div>
        <p className="muted">
          React هیچ لیست ثابتی از سرویس‌ها ندارد: هنگام بارگذاری، <code>api.php?action=registry</code> را می‌خواند
          و کارت‌ها را از روی آن می‌سازد (Service Discovery). اگر سرویس جدیدی به رجیستری PHP اضافه شود،
          بدون هیچ تغییری در React کارتش ظاهر می‌شود.
        </p>
      </div>

      <div className="card">
        <h3>♻️ Reusability (بازاستفاده) در این پروژه</h3>
        <ul className="list">
          <li><b>در React:</b> یک کامپوننت <code>ServiceCard</code> برای هر شش سرویس؛ فقط props فرق می‌کند.</li>
          <li><b>در React:</b> Hook های <code>useAsync</code> و <code>useLocalStorage</code> در چند کامپوننت استفاده شده‌اند.</li>
          <li><b>در سرور:</b> سرویس <code>invoice</code> با <code>call_service</code> سه سرویس دیگر را دوباره‌استفاده می‌کند.</li>
          <li><b>بین لایه‌ها:</b> کلاس <code>ApiClient</code> یک بار نوشته شده و در نسخه‌ی قبلی و React هر دو استفاده می‌شود.</li>
        </ul>
      </div>

      <div className="card">
        <h3>⚛️ مفاهیم React در این پروژه</h3>
        <dl className="kv">
          <div className="kv-row"><dt>Component</dt><dd>تکه‌ی مستقل UI که یک تابع است و JSX برمی‌گرداند (مثل <code>Navbar</code>)</dd></div>
          <div className="kv-row"><dt>Props</dt><dd>ورودی کامپوننت از والد؛ فقط‌خواندنی (مثل <code>service</code> در ServiceCard)</dd></div>
          <div className="kv-row"><dt>State</dt><dd>داده‌ی درون کامپوننت که با تغییرش صفحه دوباره رسم می‌شود (<code>useState</code>)</dd></div>
          <div className="kv-row"><dt>Effect</dt><dd>کار جانبی بعد از رسم، مثل fetch (<code>useEffect</code> داخل <code>useAsync</code>)</dd></div>
          <div className="kv-row"><dt>Hook سفارشی</dt><dd>منطق مشترک بین کامپوننت‌ها (<code>src/hooks.js</code>)</dd></div>
          <div className="kv-row"><dt>JSX</dt><dd>نوشتن HTML داخل جاوااسکریپت؛ هنگام build به <code>React.createElement</code> تبدیل می‌شود</dd></div>
        </dl>
      </div>
    </div>
  );
}
