import pythoncom
import win32com.server.register


class PriceCalculator:
    _reg_clsid_ = "{7B3E2C91-5D4A-4F8E-9A61-2C8D0E5F1A37}" 
    _reg_progid_ = "Shop.PriceCalculator"                    
    _reg_desc_ = "Shop price calculator COM component"
    _reg_clsctx_ = pythoncom.CLSCTX_LOCAL_SERVER            
    _public_methods_ = ["Subtotal", "Discount", "Total"]     
    TAX_PERCENT = 10

    def Subtotal(self, price, quantity):
        if price < 0 or quantity <= 0:
            raise ValueError("Invalid price or quantity")
        return float(price) * int(quantity)

    def Discount(self, amount, percent):
        if not 0 <= percent <= 100:
            raise ValueError("Discount must be between 0 and 100")
        return float(amount) * percent / 100

    def Total(self, price, quantity, discount_percent):
        amount = self.Subtotal(price, quantity)
        amount -= self.Discount(amount, discount_percent)
        return round(amount * (100 + self.TAX_PERCENT) / 100, 2)


if __name__ == "__main__":
    win32com.server.register.UseCommandLine(PriceCalculator)
