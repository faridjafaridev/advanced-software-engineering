namespace WpfThreeServices.Services;

public class OrderService
{
    private readonly InventoryService _inventoryService;
    private readonly PricingService _pricingService;

    public OrderService(InventoryService inventoryService, PricingService pricingService)
    {
        _inventoryService = inventoryService;
        _pricingService = pricingService;
    }

    public (bool IsSuccess, string Message) PlaceOrder(int productId, int quantity)
    {
        if (quantity <= 0)
            return (false, "خطا: تعداد باید بیشتر از صفر باشد.");

        var product = _inventoryService.GetAllProducts().FirstOrDefault(p => p.Id == productId);
        if (product == null)
            return (false, "خطا: کالا یافت نشد.");

        if (!_inventoryService.HasEnoughStock(productId, quantity))
            return (false, $"خطا: موجودی «{product.Name}» کافی نیست (موجودی فعلی: {product.Stock}).");

        var priceInfo = _pricingService.CalculateTotal(product.UnitPrice, quantity);

        _inventoryService.ReduceStock(productId, quantity);

        string receipt = $"سفارش ثبت شد | کالا: {product.Name} | تعداد: {quantity} | " +
                         $"جمع: {priceInfo.SubTotal:N0} | تخفیف: {priceInfo.Discount:N0} | " +
                         $"مبلغ نهایی: {priceInfo.FinalPrice:N0} تومان";

        return (true, receipt);
    }
}