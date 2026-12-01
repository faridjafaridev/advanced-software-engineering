import './globals.css';

export const metadata = {
  title: 'هم‌دانشجو | درخواست‌های دانشجویی',
  description: 'ثبت و پیگیری آسان درخواست‌های دانشجویی',
};

export default function RootLayout({ children }) {
  return (
    <html lang="fa" dir="rtl">
      <body>{children}</body>
    </html>
  );
}
