from calculator import Calculator

calc = Calculator()
print("جمع:", calc.add(10, 5))
print("تفریق:", calc.subtract(10, 5))
print("ضرب:", calc.multiply(10, 5))
print("تقسیم:", calc.divide(10, 5))

# تست خطا: تقسیم بر صفر
try:
    calc.divide(1, 0)
except ValueError as e:
    print("خطا:", e)
