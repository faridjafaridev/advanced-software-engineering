import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "خوشمزه | دستورهای ساده برای هر روز",
  description: "دستور غذای مورد علاقه‌ات را پیدا کن و با عشق بپز.",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="fa" dir="rtl">
      <body>{children}</body>
    </html>
  );
}
