#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تست سرویس قیمت‌گذاری — اجرا:  python3 test_pricing.py   (منطق + اجرای واقعی به‌صورت CGI)"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pricing

passed = total = 0
def check(title, cond, detail=""):
    global passed, total
    total += 1; passed += bool(cond)
    print(("✅ " if cond else "❌ ") + title + ("" if cond else "  → " + str(detail)))

# ---- منطق ----
s, b = pricing.handle("op=quote&amount=5000000&coupon=SAE10")
d = b["data"]
check("کد SAE10: ۱۰٪ تخفیف", s == 200 and d["discount"] == 500000, d)
check("مالیات روی مبلغ بعد از تخفیف", d["taxable"] == 4500000 and d["tax"] == 450000, d)
check("جمع نهایی", d["total_before_shipping"] == 4950000, d)
s, b = pricing.handle("op=quote&amount=1000000")
check("بدون کد تخفیف", b["data"]["discount"] == 0 and b["data"]["total_before_shipping"] == 1100000, b)
s, b = pricing.handle("op=quote&amount=1000000&tax_rate=0")
check("نرخ مالیات دلخواه (۰)", b["data"]["tax"] == 0, b)
s, b = pricing.handle("op=quote&amount=1000000&coupon=VIP20")
check("VIP20 زیر حداقل مبلغ: رد می‌شود", s == 422 and not b["ok"], (s, b))
s, b = pricing.handle("op=quote&amount=6000000&coupon=vip20")
check("VIP20 (حروف کوچک هم پذیرفته)", s == 200 and b["data"]["coupon_percent"] == 20, b)
s, b = pricing.handle("op=quote&amount=100&coupon=BAD")
check("کد نامعتبر: ۴۲۲", s == 422)
s, b = pricing.handle("op=quote")
check("amount ضروری است: ۴۰۰", s == 400)
s, b = pricing.handle("op=quote&amount=abc")
check("amount غیرعددی: ۴۰۰", s == 400)
s, b = pricing.handle("op=quote&amount=۵۰۰۰۰۰۰&coupon=SAE10")
check("ارقام فارسی پذیرفته می‌شود", s == 200 and b["data"]["discount"] == 500000, b)
s, b = pricing.handle("op=nothing")
check("عملیات ناشناخته: ۴۰۴", s == 404)
s, b = pricing.handle("op=health")
check("health", s == 200 and b["data"]["status"] == "ok")
s, b = pricing.handle("")
check("بدون op → describe", s == 200 and "operations" in b["data"])

# ---- اجرای واقعی به‌صورت CGI (مثل وب‌سرور) ----
env = dict(os.environ, QUERY_STRING="op=quote&amount=2000000&coupon=WELCOME", REQUEST_METHOD="GET")
out = subprocess.run([sys.executable, "pricing.py"], env=env, capture_output=True, cwd=HERE)
raw = out.stdout.decode("utf-8")
head, _, body = raw.partition("\r\n\r\n")
check("CGI: هدر Status و Content-Type", head.startswith("Status: 200 OK") and "application/json" in head, head)
check("CGI: بدنه JSON فارسی/یونیکد سالم", json.loads(body)["data"]["discount"] == 100000, body)
env["QUERY_STRING"] = "op=quote"
raw = subprocess.run([sys.executable, "pricing.py"], env=env, capture_output=True, cwd=HERE).stdout.decode("utf-8")
check("CGI: خطا با کد 400", raw.startswith("Status: 400"), raw[:40])

print("\n%d / %d تست قبول شد" % (passed, total))
sys.exit(0 if passed == total else 1)
