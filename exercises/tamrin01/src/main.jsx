/**
 * src/main.jsx — نقطه‌ی شروع برنامه‌ی React
 * React و ReactDOM از CDN بارگذاری می‌شوند (متغیرهای سراسری)؛ این فایل فقط
 * کامپوننت ریشه (App) را داخل <div id="root"> صفحه سوار (mount) می‌کند.
 */
import App from './App.jsx';

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(<App />);
