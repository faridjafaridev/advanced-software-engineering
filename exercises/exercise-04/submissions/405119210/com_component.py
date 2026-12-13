import win32com.server.register


class CalculatorCOM:
    _reg_clsid_ = '{B8F7C2A1-4D3E-4A91-9C2F-1234567890AB}'
    _reg_desc_ = 'Student COM Calculator Component'
    _reg_progid_ = 'Student.CalculatorCOM'
    _public_methods_ = ['Add', 'Multiply', 'ApplyDiscount']

    def Add(self, a, b):
        return float(a) + float(b)

    def Multiply(self, a, b):
        return float(a) * float(b)

    def ApplyDiscount(self, price, percent):
        p = float(price)
        d = float(percent)
        if p < 0 or d < 0 or d > 100:
            return -1
        return p - (p * d / 100.0)


if __name__ == '__main__':
    win32com.server.register.UseCommandLine(CalculatorCOM)
