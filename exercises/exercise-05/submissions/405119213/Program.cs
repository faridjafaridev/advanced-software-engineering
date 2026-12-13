// سرویس سفارش (C#) - برای محاسبه فاکتور، سرویس کاتالوگ (PHP) را فراخوانی می‌کند
var builder = WebApplication.CreateBuilder(args);

builder.Services.AddHttpClient("catalog", c =>
{
    c.BaseAddress = new Uri("http://localhost:8001"); // آدرس سرویس PHP
});

var app = builder.Build();

// GET /orders/calculate?productId=1&quantity=2
app.MapGet("/orders/calculate", async (int productId, int quantity, IHttpClientFactory factory) =>
{
    var client = factory.CreateClient("catalog");

    // فراخوانی سرویس PHP
    var response = await client.GetAsync($"/products/{productId}");
    if (!response.IsSuccessStatusCode)
        return Results.NotFound(new { error = "Product not found in catalog service" });

    var product = await response.Content.ReadFromJsonAsync<ProductDto>();
    if (product is null)
        return Results.Problem("Invalid response from catalog service");

    var total = product.Price * quantity;

    return Results.Ok(new
    {
        product = product.Name,
        unitPrice = product.Price,
        quantity,
        totalPrice = total
    });
});

app.Run("http://localhost:5000");

record ProductDto(int Id, string Name, long Price)
{
    // نام فیلدهای JSON حروف کوچک است؛ دیسریالایز به صورت case-insensitive انجام می‌شود
}
