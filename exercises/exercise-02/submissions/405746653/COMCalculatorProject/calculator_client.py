import win32com.client
import pywintypes

calculator = win32com.client.Dispatch(
    "AdvancedSoftware.Calculator"
)

print("Addition:", calculator.Add(10, 5))
print("Subtraction:", calculator.Subtract(10, 5))
print("Multiplication:", calculator.Multiply(10, 5))
print("Division:", calculator.Divide(10, 5))

try:
    print("Division by zero:", calculator.Divide(10, 0))

except pywintypes.com_error:
    print("Error: Cannot divide by zero")