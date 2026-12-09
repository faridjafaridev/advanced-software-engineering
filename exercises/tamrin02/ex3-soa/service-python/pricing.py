#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
======================================================================
 تمرین ۳ — سرویس مستقل شماره ۲: «سرویس قیمت‌گذاری» (Pricing Service)   زبان: Python
======================================================================
وظیفه: گرفتن مبلغ سفارش و کد تخفیف، و برگرداندن «تخفیف، مالیات و مبلغ بعد از مالیات».

استقلال سرویس (اصل SOA):
  - این سرویس هیچ اطلاعی از سرویس ارسال (PHP) ندارد و برعکس. هر کدام فقط قرارداد (ورودی/خروجی JSON) خودش را دارد.
  - فقط کتابخانه‌های استاندارد پایتون استفاده شده (بدون pip install) تا روی هاست اشتراکی هم کار کند.

دو حالت اجرا (همان کد):
  ۱) CGI روی هاست cPanel:    https://.../service-python/pricing.py?op=quote&amount=5000000&coupon=SAE10
  ۲) سرور مستقل (برای تست):  python3 pricing.py --serve 8001   →  http://localhost:8001/?op=describe

عملیات (op):
  describe  → توضیح قرارداد سرویس
  health    → سلامت سرویس
  quote     → amount (ریال، ضروری) ، coupon (اختیاری) ، tax_rate (اختیاری، ۰ تا ۳۰؛ پیش‌فرض ۱۰ — نرخ نمونه)
"""
import json
import os
import sys
from urllib.parse import parse_qs, urlparse

SERVICE_NAME = "pricing-service"
VERSION = "1.0.0"
DEFAULT_TAX_RATE = 10.0   # درصد؛ نرخ نمونه برای تمرین (قانونی نیست)

# کدهای تخفیف: نام → (درصد تخفیف، حداقل مبلغ سفارش به ریال)
COUPONS = {
    "SAE10": (10, 0),
    "WELCOME": (5, 0),
    "VIP20": (20, 5000000),   # فقط برای سفارش‌های حداقل ۵ میلیون ریال
}


class ServiceError(Exception):
    """خطای قابل‌نمایش به مشتری (ورودی نامعتبر)؛ کد HTTP همراه آن است."""
    def __init__(self, message, status=400):
        Exception.__init__(self, message)
        self.message = message
        self.status = status


def envelope(ok, data=None, error=None):
    """قالب یکسان پاسخ همه‌ی عملیات؛ مشتری همیشه همین ساختار را می‌بیند."""
    body = {"ok": ok, "service": SERVICE_NAME, "language": "Python " + sys.version.split()[0]}
    if ok:
        body["data"] = data
    else:
        body["error"] = error
    return body


def to_int(value, name, minimum=0):
    """تبدیل ورودی متنی به عدد صحیح با اعتبارسنجی (ارقام فارسی هم پذیرفته می‌شود)."""
    table = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
    try:
        n = int(str(value).translate(table).strip())
    except (TypeError, ValueError):
        raise ServiceError("پارامتر %s باید عدد صحیح باشد" % name)
    if n < minimum:
        raise ServiceError("پارامتر %s نباید کمتر از %d باشد" % (name, minimum))
    return n


def quote(amount, coupon, tax_rate):
    """منطق اصلی: محاسبه‌ی تخفیف و مالیات. (تابع خالص؛ جدا از لایه‌ی وب و قابل تست)"""
    percent = 0
    if coupon:
        code = coupon.strip().upper()
        if code not in COUPONS:
            raise ServiceError("کد تخفیف نامعتبر است: " + coupon, 422)
        percent, minimum = COUPONS[code]
        if amount < minimum:
            raise ServiceError("این کد تخفیف فقط برای سفارش حداقل %d ریال است" % minimum, 422)
    discount = round(amount * percent / 100)
    taxable = amount - discount
    tax = round(taxable * tax_rate / 100)
    return {
        "amount": amount,
        "coupon": coupon.strip().upper() if coupon else None,
        "coupon_percent": percent,
        "discount": discount,
        "taxable": taxable,
        "tax_rate": tax_rate,
        "tax": tax,
        "total_before_shipping": taxable + tax,
    }


def handle(query_string):
    """
    نقطه‌ی ورود منطق وب: رشته‌ی query را می‌گیرد و (کد HTTP، بدنه‌ی پاسخ) را برمی‌گرداند.
    هم در حالت CGI و هم در حالت سرور مستقل از همین تابع استفاده می‌شود.
    """
    q = {k: v[0] for k, v in parse_qs(query_string, keep_blank_values=False).items()}
    op = q.get("op", "describe")
    try:
        if op == "health":
            return 200, envelope(True, {"status": "ok", "version": VERSION})
        if op == "describe":
            return 200, envelope(True, {
                "name": SERVICE_NAME, "version": VERSION,
                "operations": {
                    "health": "سلامت سرویس",
                    "quote": {"params": ["amount (ریال، ضروری)", "coupon (اختیاری)", "tax_rate (اختیاری، ۰ تا ۳۰)"],
                              "returns": ["discount", "taxable", "tax", "total_before_shipping"]},
                },
                "coupons": sorted(COUPONS.keys()),
            })
        if op == "quote":
            if "amount" not in q:
                raise ServiceError("پارامتر amount ضروری است")
            amount = to_int(q["amount"], "amount", 0)
            rate = DEFAULT_TAX_RATE
            if "tax_rate" in q:
                rate = float(to_int(q["tax_rate"], "tax_rate", 0))
                if rate > 30:
                    raise ServiceError("tax_rate نباید بیشتر از ۳۰ باشد")
            return 200, envelope(True, quote(amount, q.get("coupon", ""), rate))
        raise ServiceError("عملیات ناشناخته: " + op, 404)
    except ServiceError as e:
        return e.status, envelope(False, error=e.message)
    except Exception:   # خطای پیش‌بینی‌نشده: جزئیات را به مشتری نشان نمی‌دهیم
        return 500, envelope(False, error="خطای داخلی سرویس")


STATUS_TEXT = {200: "OK", 400: "Bad Request", 404: "Not Found", 422: "Unprocessable Entity", 500: "Internal Server Error"}


def run_cgi():
    """حالت CGI: وب‌سرور query را در متغیر محیطی QUERY_STRING می‌دهد و ما خروجی HTTP را چاپ می‌کنیم."""
    status, body = handle(os.environ.get("QUERY_STRING", ""))
    payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
    head = ("Status: %d %s\r\nContent-Type: application/json; charset=utf-8\r\n"
            "Access-Control-Allow-Origin: *\r\nCache-Control: no-store\r\n\r\n" % (status, STATUS_TEXT.get(status, "")))
    sys.stdout.buffer.write(head.encode("ascii") + payload)


def run_standalone(port):
    """حالت سرور مستقل برای تست روی کامپیوتر خودت (بدون هاست)."""
    from http.server import BaseHTTPRequestHandler, HTTPServer

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            status, body = handle(urlparse(self.path).query)
            payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, fmt, *args):
            pass   # لاگ کنسول را ساکت می‌کنیم

    print("Pricing service on http://localhost:%d/?op=describe" % port)
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()


if __name__ == "__main__":
    if "--serve" in sys.argv:
        i = sys.argv.index("--serve")
        run_standalone(int(sys.argv[i + 1]) if len(sys.argv) > i + 1 else 8001)
    else:
        run_cgi()
