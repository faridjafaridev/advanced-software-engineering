
namespace PricingComponent;

public class StandardPricingEngine : IPricingEngine
{
    private const decimal TaxRate = 0.10m; 

    private readonly Dictionary<string, decimal> _validCoupons = new(StringComparer.OrdinalIgnoreCase)
    {
        { "STUDENT20", 0.20m },
        { "WELCOME10", 0.10m }
    };

    public event Action<string>? OnDiscountApplied;

    public InvoiceSummary CalculateInvoice(List<CartItem> items, string? discountCode = null)
    {
        if (items == null || items.Count == 0)
        {
            throw new ArgumentException("سبد خرید نمی‌تواند خالی باشد.");
        }

        decimal subtotal = items.Sum(item => item.UnitPrice * item.Quantity);
        decimal discountAmount = ApplyCoupon(subtotal, discountCode);
        decimal taxableAmount = subtotal - discountAmount;
        decimal taxAmount = Math.Round(taxableAmount * TaxRate, 2);
        decimal finalTotal = taxableAmount + taxAmount;

        return new InvoiceSummary(subtotal, discountAmount, taxAmount, finalTotal);
    }

    private decimal ApplyCoupon(decimal subtotal, string? discountCode)
    {
        if (string.IsNullOrWhiteSpace(discountCode))
            return 0m;

        if (_validCoupons.TryGetValue(discountCode.Trim(), out decimal rate))
        {
            decimal discount = Math.Round(subtotal * rate, 2);
            OnDiscountApplied?.Invoke($"کد تخفیف {discountCode.ToUpper()} با نرخ {rate * 100}% اعمال شد.");
            return discount;
        }

        return 0m;
    }

}