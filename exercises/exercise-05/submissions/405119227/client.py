import win32com.client

# ساخت شیء COM با استفاده از ProgID
calc = win32com.client.Dispatch("Python.Calculator")

print("Add:", calc.Add(10, 5))
print("Subtract:", calc.Subtract(10, 5))
print("Multiply:", calc.Multiply(10, 5))
print("Divide:", calc.Divide(10, 5))

# تست خطا: تقسیم بر صفر
try:
    calc.Divide(1, 0)
except Exception as e:
    print("Error:", e)
