
using System.Runtime.InteropServices;

namespace CalculatorComponent.Interfaces;

[ComVisible(true)]
[Guid("A2C0D8B1-7F4E-4A92-9D31-6E8B5C2F1041")]
[InterfaceType(ComInterfaceType.InterfaceIsDual)]
public interface ICalculator
{
    double Add(double a, double b);

    double Subtract(double a, double b);

    double Multiply(double a, double b);

    double Divide(double a, double b);
}
