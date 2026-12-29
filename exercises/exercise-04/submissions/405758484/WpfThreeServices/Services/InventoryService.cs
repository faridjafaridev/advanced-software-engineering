using WpfThreeServices.Data.Entities;

namespace WpfThreeServices.Services;

public class InventoryService
{
    private readonly List<Product> _products = new()
        {
            new Product { Id = 1, Name = "لپ‌تاپ", UnitPrice = 35_000_000, Stock = 5 },
            new Product { Id = 2, Name = "ماوس بی‌سیم", UnitPrice = 850_000, Stock = 15 },
            new Product { Id = 3, Name = "کیبورد مکانیکال", UnitPrice = 2_400_000, Stock = 8 }
        };

    public List<Product> GetAllProducts() => _products;

    public bool HasEnoughStock(int productId, int quantity)
    {
        var product = _products.FirstOrDefault(p => p.Id == productId);
        return product != null && product.Stock >= quantity;
    }

    public void ReduceStock(int productId, int quantity)
    {
        var product = _products.FirstOrDefault(p => p.Id == productId);
        if (product != null)
        {
            product.Stock -= quantity;
        }
    }
}