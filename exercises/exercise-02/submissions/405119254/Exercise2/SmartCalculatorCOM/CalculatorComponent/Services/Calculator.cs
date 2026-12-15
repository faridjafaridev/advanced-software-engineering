
using System.Runtime.InteropServices;
using CalculatorComponent.Interfaces;

namespace CalculatorComponent.Services;

[ComVisible(true)]
[Guid("B3D1E9C2-8A5F-4BA3-AE42-7F9C6D3A2052")]
[ProgId("SmartCalculator.Calculator")]
[ClassInterface(ClassInterfaceType.None)]
public class Calculator : ICalculator
{
    public double Add(double a, double b)
    {
        return a + b;
    }

    public double Subtract(double a, double b)
    {
        return a - b;
    }

    public double Multiply(double a, double b)
    {
        return a * b;
    }

    public double Divide(double a, double b)
    {
        if (b == 0)
        {
            throw new DivideByZeroException("Cannot divide by zero.");
        }

        return a / b;
    }
}
