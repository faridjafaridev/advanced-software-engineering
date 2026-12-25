import pythoncom
import win32com.server.register


class Calculator:

    _public_methods_ = [
        'Add',
        'Subtract',
        'Multiply',
        'Divide'
    ]

    _reg_progid_ = "AdvancedSoftware.Calculator"
    _reg_clsid_ = "{7A6F3C21-9B42-4D85-A123-6E8F0C5B7291}"
    _reg_desc_ = "COM Calculator Component"
    _reg_clsctx_ = pythoncom.CLSCTX_LOCAL_SERVER

    def Add(self, a, b):
        return a + b

    def Subtract(self, a, b):
        return a - b

    def Multiply(self, a, b):
        return a * b

    def Divide(self, a, b):
        if b == 0:
            raise ValueError("Cannot divide by zero")

        return a / b


if __name__ == '__main__':
    win32com.server.register.UseCommandLine(Calculator)