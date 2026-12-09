using PricingComponent;

internal class Program
{

    private static void Main()
    {

        try
        {
            IPricingEngine pricingComponent = new StandardPricingEngine();

            pricingComponent.OnDiscountApplied += message => Console.WriteLine($"[رویداد مؤلفه]: {message}");

            List<CartItem> basket = new List<CartItem>
                {
                    new CartItem("کیبورد مکانیکال", 2500000m, 1),
                    new CartItem("ماوس بی‌سیم", 1200000m, 2)
                };

            InvoiceSummary summary = pricingComponent.CalculateInvoice(basket, "STUDENT20");

            Console.WriteLine($"جمع کل اولیه: {summary.Subtotal:N0} تومان");
            Console.WriteLine($"مبلغ تخفیف:   {summary.DiscountAmount:N0} تومان");
            Console.WriteLine($"مالیات:       {summary.TaxAmount:N0} تومان");
            Console.WriteLine($"مبلغ نهایی:   {summary.FinalTotal:N0} تومان");
        }
        catch (Exception ex)
        {
            Console.WriteLine($"خطا در اجرای مؤلفه: {ex.Message}");
        }

    }

}