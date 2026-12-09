using System.Runtime.InteropServices;

[ComVisible(true)]
[Guid("9F3C2B10-8E7D-4A6B-8C5D-2F1E0D9C8B7A")]
[ProgId("UniversityLab.CurrencyConverter")]
[ClassInterface(ClassInterfaceType.None)]
public class CurrencyConverterCom : ICurrencyConverterCom
{
    private const double ExchangeRate = 68500.0;

    public double ConvertUsdToIrr(double usdAmount)
    {
        if (usdAmount < 0)
        {
            throw new ArgumentOutOfRangeException(nameof(usdAmount), "مبلغ ارزی نمی‌تواند منفی باشد.");
        }

        return usdAmount * ExchangeRate;
    }

    public string GetComponentInfo()
    {
        return "Standard COM Component v1.0 - Built with .NET COM Interop";
    }
}