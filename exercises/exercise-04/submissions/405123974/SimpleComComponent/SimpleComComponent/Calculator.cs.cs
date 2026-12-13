using System.Runtime.InteropServices;

namespace SimpleComComponent
{
    [ComVisible(true)]
    [Guid("A1234567-1234-4567-8901-123456789001")]
    [InterfaceType(ComInterfaceType.InterfaceIsDual)]
    public interface ICalculator
    {
        int Add(int a, int b);
    }

    [ComVisible(true)]
    [Guid("B1234567-1234-4567-8901-123456789001")]
    [ClassInterface(ClassInterfaceType.None)]
    [ProgId("SimpleCom.Calculator")]
    public class Calculator : ICalculator
    {
        public int Add(int a, int b)
        {
            return a + b;
        }
    }
}
