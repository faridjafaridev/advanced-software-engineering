
namespace WpfThreeServices.Data.Entities;

public class Product
{
    public int Id { get; set; }
    public string Name { get; set; } = string.Empty;
    public decimal UnitPrice { get; set; }
    public int Stock { get; set; }

    public override string ToString() => $"{Name} ({UnitPrice:N0} تومان - موجودی: {Stock})";
}