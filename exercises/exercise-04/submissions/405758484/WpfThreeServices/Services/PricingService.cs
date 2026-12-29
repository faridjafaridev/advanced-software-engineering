namespace WpfThreeServices.Services;

public class PricingService
{
    public (decimal SubTotal, decimal Discount, decimal FinalPrice) CalculateTotal(decimal unitPrice, int quantity)
    {
        decimal subTotal = unitPrice * quantity;
        decimal discount = quantity >= 3 ? subTotal * 0.10m : 0;
        decimal finalPrice = subTotal - discount;

        return (subTotal, discount, finalPrice);
    }
}
