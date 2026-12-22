using HomeFix.Feedback.Api.Data;
using HomeFix.Feedback.Api.Clients;
using HomeFix.Feedback.Api.OpenApi;
using HomeFix.Feedback.Api.Services;
using Microsoft.AspNetCore.OpenApi;

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddHttpClient();
// Add services to the container.
builder.Services.AddControllers()
    .AddApplicationPart(typeof(Program).Assembly);
// Learn more about configuring OpenAPI at https://aka.ms/aspnet/openapi
builder.Services.AddOpenApi(options =>
{
    options.AddDocumentTransformer<FeedbackOpenApiTransformer>();
});

// Register Feedback database (SQLite) using configuration and content root path
builder.Services.AddFeedbackDatabase(builder.Configuration, builder.Environment.ContentRootPath);

// Register typed HTTP clients for upstream Python services
builder.Services.AddSingleton<IIdentityClient>(sp =>
{
    var httpClient = sp.GetRequiredService<IHttpClientFactory>().CreateClient();
    httpClient.BaseAddress = new Uri(builder.Configuration["IDENTITY_SERVICE_URL"] ?? "http://127.0.0.1:5003");
    httpClient.Timeout = TimeSpan.FromSeconds(10);
    return new IdentityClient(httpClient, httpClient.BaseAddress!.ToString());
});

builder.Services.AddSingleton<IBookingClient>(sp =>
{
    var httpClient = sp.GetRequiredService<IHttpClientFactory>().CreateClient();
    httpClient.BaseAddress = new Uri(builder.Configuration["BOOKING_SERVICE_URL"] ?? "http://127.0.0.1:5002");
    httpClient.Timeout = TimeSpan.FromSeconds(10);
    return new BookingClient(httpClient, httpClient.BaseAddress!.ToString());
});

// Register feedback business service
builder.Services.AddScoped<IFeedbackService, FeedbackService>();
builder.Services.AddScoped<FeedbackStatisticsService>();

var app = builder.Build();

// Configure the HTTP request pipeline.
if (app.Environment.IsDevelopment())
{
    app.MapOpenApi();
}

app.UseHttpsRedirection();

app.UseAuthorization();

app.MapControllers();

app.Run();

// Expose Program for WebApplicationFactory in tests
public partial class Program { }
