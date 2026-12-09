namespace PricingComponent;

public record CartItem(string ProductName, decimal UnitPrice, int Quantity);

public record InvoiceSummary(decimal Subtotal, decimal DiscountAmount, decimal TaxAmount, decimal FinalTotal);

public interface IPricingEngine
{
    event Action<string>? OnDiscountApplied;
    InvoiceSummary CalculateInvoice(List<CartItem> items, string? discountCode = null);
}