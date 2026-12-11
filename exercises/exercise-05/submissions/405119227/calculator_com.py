import win32com.server.register
from win32com.server.exception import COMException


class Calculator:
    # شناسه یکتای مولفه (CLSID). می‌توانی با uuid.uuid4() یکی جدید بسازی.
    _reg_clsid_ = "{6E3C2B4A-8B5F-4C7E-9F21-3A1D5C7B9E10}"
    # نام قابل‌خواندن مولفه (ProgID) که کلاینت با آن مولفه را پیدا می‌کند
    _reg_progid_ = "Python.Calculator"
    _reg_desc_ = "Simple Calculator COM Component"

    # متدهایی که از بیرون قابل دسترسی‌اند (رابط مولفه)
    _public_methods_ = ["Add", "Subtract", "Multiply", "Divide"]

    def Add(self, a, b):
        return a + b

    def Subtract(self, a, b):
        return a - b

    def Multiply(self, a, b):
        return a * b

    def Divide(self, a, b):
        if b == 0:
            raise COMException(desc="Division by zero")
        return a / b


if __name__ == "__main__":
    # ثبت مولفه:        python calculator_com.py
    # حذف ثبت مولفه:    python calculator_com.py --unregister
    win32com.server.register.UseCommandLine(Calculator)
