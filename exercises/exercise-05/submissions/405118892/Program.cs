// TaxService - سرویس محاسبه مالیات (ارائه‌دهنده سرویس) - زبان C#
// نقطه دسترسی: GET /api/tax?amount=1000

var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();

app.MapGet("/api/tax", (decimal amount) =>
{
    if (amount < 0)
        return Results.BadRequest(new { error = "amount must be positive" });

    decimal rate = 0.09m;                         // نرخ مالیات ۹٪
    decimal tax = Math.Round(amount * rate, 2);   // مبلغ مالیات

    return Results.Ok(new
    {
        service = "TaxService (C#)",
        amount,
        rate,
        tax,
        total = amount + tax
    });
});

app.Run("http://localhost:5001");
