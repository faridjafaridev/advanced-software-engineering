using System;
using System.Collections.Generic;
using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Http;
using Microsoft.Extensions.DependencyInjection;

WebApplicationBuilder builder = WebApplication.CreateBuilder(args);

builder.Services.AddCors(options =>
{
    options.AddPolicy("AllowVanillaJsClient", policy =>
    {
        policy.AllowAnyOrigin()
              .AllowAnyMethod()
              .AllowAnyHeader();
    });
});

WebApplication app = builder.Build();

app.UseCors("AllowVanillaJsClient");

List<ProductItem> products = new List<ProductItem>
{
    new ProductItem(101, "لپ‌تاپ ایسوس VivoBook 15", "کالای دیجیتال", 34500000m, 4),
    new ProductItem(102, "کیبورد مکانیکال Keychron K2", "لوازم جانبی", 4800000m, 11),
    new ProductItem(103, "مانیتور ۲۷ اینچ LG UltraGear", "نمایشگر", 18900000m, 0),
    new ProductItem(104, "ماوس بی‌سیم Logitech MX Master 3S", "لوازم جانبی", 5200000m, 7)
};

app.MapGet("/api/products", () =>
{
    try
    {
        return Results.Ok(new
        {
            ServiceProvider = "CatalogService (C# .NET)",
            Timestamp = DateTime.Now.ToString("HH:mm:ss"),
            Items = products
        });
    }
    catch (Exception ex)
    {
        return Results.Problem($"خطا در بازیابی اطلاعات: {ex.Message}");
    }
});

app.MapPost("/api/products", (NewProductRequest request) =>
{
    try
    {
        if (string.IsNullOrWhiteSpace(request.Title) || request.PriceToman <= 0)
            return Results.BadRequest(new { Message = "عنوان کالا و قیمت معتبر الزامی است." });

        int nextId = products.Count > 0 ? products[^1].Id + 1 : 101;

        ProductItem createdItem = new ProductItem(
            nextId,
            request.Title.Trim(),
            string.IsNullOrWhiteSpace(request.Category) ? "عمومی" : request.Category.Trim(),
            request.PriceToman,
            request.Stock
        );

        products.Add(createdItem);

        return Results.Ok(createdItem);
    }
    catch (Exception ex)
    {
        return Results.Problem($"خطا در ثبت کالا: {ex.Message}");
    }
});

app.Run("http://localhost:5002");

public record ProductItem(int Id, string Title, string Category, decimal PriceToman, int Stock);
public record NewProductRequest(string Title, string Category, decimal PriceToman, int Stock);