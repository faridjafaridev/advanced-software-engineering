import win32com.client

calc = win32com.client.Dispatch("Shop.PriceCalculator")
print("Subtotal:", calc.Subtotal(500000, 3))    # 1500000
print("Discount:", calc.Discount(1500000, 10))  # 150000
print("Total   :", calc.Total(500000, 3, 10))   # 1485000
