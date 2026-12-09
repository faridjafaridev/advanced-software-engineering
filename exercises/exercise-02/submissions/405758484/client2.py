import win32com.client

# اتصال به مولفه COM کامپایل‌شده با C# از داخل پایتون

converter = win32com.client.Dispatch("UniversityLab.CurrencyConverter")

print(converter.GetComponentInfo())
amount_irr = converter.ConvertUsdToIrr(250.0)
print(f"250 USD = {amount_irr:,.0f} IRR")