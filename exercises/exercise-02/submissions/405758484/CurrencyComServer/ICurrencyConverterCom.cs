using System.Runtime.InteropServices;

[ComVisible(true)]
[Guid("7A9B1E42-3C5D-4F8A-9B12-1E4D6C8A9011")]
[InterfaceType(ComInterfaceType.InterfaceIsDual)]
public interface ICurrencyConverterCom
{
    double ConvertUsdToIrr(double usdAmount);
    string GetComponentInfo();
}
