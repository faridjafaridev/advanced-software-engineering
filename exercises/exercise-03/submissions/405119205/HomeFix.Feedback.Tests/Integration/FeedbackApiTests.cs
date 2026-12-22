using HomeFix.Feedback.Api.DTOs;
using HomeFix.Feedback.Api.Services;
using HomeFix.Feedback.Api.Clients;
using HomeFix.Feedback.Api.Data;
using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Configuration;
using System.Net;
using System.Text.Json;

namespace HomeFix.Feedback.Tests.Integration;

public class FeedbackApiTests : IClassFixture<FeedbackApiFactory>, IAsyncLifetime
{
    private readonly FeedbackApiFactory _factory;
    private readonly HttpClient _client;

    public FeedbackApiTests(FeedbackApiFactory factory)
    {
        _factory = factory;
        _client = factory.CreateClient();
    }

    public Task InitializeAsync() => Task.CompletedTask;

    public async Task DisposeAsync()
    {
        using var scope = _factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<FeedbackDbContext>();
        db.Feedbacks.RemoveRange(db.Feedbacks);
        await db.SaveChangesAsync();
    }

    [Fact]
    public async Task ValidCustomer_CompletedBooking_Returns201()
    {
        // Arrange
        _factory.IdentityClient.SetToken("valid-token", 42, "CUSTOMER", "Test Customer", "customer@example.com", "+1234567890");
        _factory.BookingClient.SetBooking("HF-001", "Plumbing Repair", "COMPLETED", "PAID");

        _client.DefaultRequestHeaders.Authorization = new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", "valid-token");

        var request = new { bookingCode = "HF-001", rating = 5, comment = "Excellent service." };
        var content = new StringContent(JsonSerializer.Serialize(request), System.Text.Encoding.UTF8, "application/json");

        // Act
        var response = await _client.PostAsync("/api/feedback", content);

        // Assert
        Assert.Equal(HttpStatusCode.Created, response.StatusCode);
    }

    [Fact]
    public async Task MissingAuthorizationHeader_Returns401()
    {
        // Arrange
        var request = new { bookingCode = "HF-001", rating = 5, comment = "Test" };
        var content = new StringContent(JsonSerializer.Serialize(request), System.Text.Encoding.UTF8, "application/json");

        // Act
        var response = await _client.PostAsync("/api/feedback", content);

        // Assert
        Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
    }

    [Fact]
    public async Task InvalidToken_Returns401()
    {
        // Arrange
        _factory.IdentityClient.SetUnauthorized();

        _client.DefaultRequestHeaders.Authorization = new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", "bad-token");

        var request = new { bookingCode = "HF-001", rating = 5, comment = "Test" };
        var content = new StringContent(JsonSerializer.Serialize(request), System.Text.Encoding.UTF8, "application/json");

        // Act
        var response = await _client.PostAsync("/api/feedback", content);

        // Assert
        Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
    }

    [Fact]
    public async Task AdminRole_Returns403()
    {
        // Arrange
        _factory.IdentityClient.SetToken("admin-token", 1, "ADMIN", "Admin User", "admin@example.com", null);

        _client.DefaultRequestHeaders.Authorization = new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", "admin-token");

        var request = new { bookingCode = "HF-001", rating = 5, comment = "Test" };
        var content = new StringContent(JsonSerializer.Serialize(request), System.Text.Encoding.UTF8, "application/json");

        // Act
        var response = await _client.PostAsync("/api/feedback", content);

        // Assert
        Assert.Equal(HttpStatusCode.Forbidden, response.StatusCode);
    }

    [Fact]
    public async Task ProviderRole_Returns403()
    {
        // Arrange
        _factory.IdentityClient.SetToken("provider-token", 2, "PROVIDER", "Provider User", "provider@example.com", "+1234567890");

        _client.DefaultRequestHeaders.Authorization = new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", "provider-token");

        var request = new { bookingCode = "HF-001", rating = 5, comment = "Test" };
        var content = new StringContent(JsonSerializer.Serialize(request), System.Text.Encoding.UTF8, "application/json");

        // Act
        var response = await _client.PostAsync("/api/feedback", content);

        // Assert
        Assert.Equal(HttpStatusCode.Forbidden, response.StatusCode);
    }

    [Fact]
    public async Task BookingBelongsToAnotherCustomer_Returns403()
    {
        // Arrange
        _factory.IdentityClient.SetToken("customer-token", 42, "CUSTOMER", "Customer A", "a@example.com", null);
        _factory.BookingClient.SetForbidden();

        _client.DefaultRequestHeaders.Authorization = new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", "customer-token");

        var request = new { bookingCode = "HF-001", rating = 5, comment = "Test" };
        var content = new StringContent(JsonSerializer.Serialize(request), System.Text.Encoding.UTF8, "application/json");

        // Act
        var response = await _client.PostAsync("/api/feedback", content);

        // Assert
        Assert.Equal(HttpStatusCode.Forbidden, response.StatusCode);
    }

    [Fact]
    public async Task BookingNotFound_Returns404()
    {
        // Arrange
        _factory.IdentityClient.SetToken("customer-token", 42, "CUSTOMER", "Customer A", "a@example.com", null);
        _factory.BookingClient.SetNotFound();

        _client.DefaultRequestHeaders.Authorization = new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", "customer-token");

        var request = new { bookingCode = "HF-NONE", rating = 5, comment = "Test" };
        var content = new StringContent(JsonSerializer.Serialize(request), System.Text.Encoding.UTF8, "application/json");

        // Act
        var response = await _client.PostAsync("/api/feedback", content);

        // Assert
        Assert.Equal(HttpStatusCode.NotFound, response.StatusCode);
    }

    [Fact]
    public async Task BookingNotCompleted_Returns409()
    {
        // Arrange
        _factory.IdentityClient.SetToken("customer-token", 42, "CUSTOMER", "Customer A", "a@example.com", null);
        _factory.BookingClient.SetBooking("HF-001", "Plumbing Repair", "PENDING", "UNPAID");

        _client.DefaultRequestHeaders.Authorization = new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", "customer-token");

        var request = new { bookingCode = "HF-001", rating = 5, comment = "Test" };
        var content = new StringContent(JsonSerializer.Serialize(request), System.Text.Encoding.UTF8, "application/json");

        // Act
        var response = await _client.PostAsync("/api/feedback", content);

        // Assert
        Assert.Equal(HttpStatusCode.Conflict, response.StatusCode);
    }

    [Fact]
    public async Task DuplicateFeedback_Returns409()
    {
        // Arrange
        _factory.IdentityClient.SetToken("customer-token", 42, "CUSTOMER", "Customer A", "a@example.com", null);
        _factory.BookingClient.SetBooking("HF-001", "Plumbing Repair", "COMPLETED", "PAID");

        _client.DefaultRequestHeaders.Authorization = new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", "customer-token");

        var request = new { bookingCode = "HF-001", rating = 5, comment = "First" };
        var content = new StringContent(JsonSerializer.Serialize(request), System.Text.Encoding.UTF8, "application/json");

        // First submission
        var response1 = await _client.PostAsync("/api/feedback", content);
        Assert.Equal(HttpStatusCode.Created, response1.StatusCode);

        // Second submission for same booking
        var response2 = await _client.PostAsync("/api/feedback", content);

        // Assert
        Assert.Equal(HttpStatusCode.Conflict, response2.StatusCode);
    }

    [Fact]
    public async Task RatingZero_Returns400()
    {
        // Arrange
        _factory.IdentityClient.SetToken("customer-token", 42, "CUSTOMER", "Customer A", "a@example.com", null);
        _factory.BookingClient.SetBooking("HF-001", "Plumbing Repair", "COMPLETED", "PAID");

        _client.DefaultRequestHeaders.Authorization = new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", "customer-token");

        var request = new { bookingCode = "HF-001", rating = 0, comment = "Test" };
        var content = new StringContent(JsonSerializer.Serialize(request), System.Text.Encoding.UTF8, "application/json");

        // Act
        var response = await _client.PostAsync("/api/feedback", content);

        // Assert
        Assert.Equal(HttpStatusCode.BadRequest, response.StatusCode);
    }

    [Fact]
    public async Task RatingSix_Returns400()
    {
        // Arrange
        _factory.IdentityClient.SetToken("customer-token", 42, "CUSTOMER", "Customer A", "a@example.com", null);
        _factory.BookingClient.SetBooking("HF-001", "Plumbing Repair", "COMPLETED", "PAID");

        _client.DefaultRequestHeaders.Authorization = new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", "customer-token");

        var request = new { bookingCode = "HF-001", rating = 6, comment = "Test" };
        var content = new StringContent(JsonSerializer.Serialize(request), System.Text.Encoding.UTF8, "application/json");

        // Act
        var response = await _client.PostAsync("/api/feedback", content);

        // Assert
        Assert.Equal(HttpStatusCode.BadRequest, response.StatusCode);
    }

    [Fact]
    public async Task CommentOver500Chars_Returns400()
    {
        // Arrange
        _factory.IdentityClient.SetToken("customer-token", 42, "CUSTOMER", "Customer A", "a@example.com", null);
        _factory.BookingClient.SetBooking("HF-001", "Plumbing Repair", "COMPLETED", "PAID");

        _client.DefaultRequestHeaders.Authorization = new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", "customer-token");

        var request = new { bookingCode = "HF-001", rating = 5, comment = new string('A', 501) };
        var content = new StringContent(JsonSerializer.Serialize(request), System.Text.Encoding.UTF8, "application/json");

        // Act
        var response = await _client.PostAsync("/api/feedback", content);

        // Assert
        Assert.Equal(HttpStatusCode.BadRequest, response.StatusCode);
    }

    [Fact]
    public async Task UnknownJsonProperty_Returns400()
    {
        // Arrange
        _factory.IdentityClient.SetToken("customer-token", 42, "CUSTOMER", "Customer A", "a@example.com", null);
        _factory.BookingClient.SetBooking("HF-001", "Plumbing Repair", "COMPLETED", "PAID");

        _client.DefaultRequestHeaders.Authorization = new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", "customer-token");

        var json = """{"bookingCode":"HF-001","rating":5,"comment":"Test","customerId":999}""";
        var content = new StringContent(json, System.Text.Encoding.UTF8, "application/json");

        // Act
        var response = await _client.PostAsync("/api/feedback", content);

        // Assert
        Assert.Equal(HttpStatusCode.BadRequest, response.StatusCode);
    }

    [Fact]
    public async Task IdentityServiceUnavailable_Returns503()
    {
        // Arrange
        _factory.IdentityClient.SetUnavailable();

        _client.DefaultRequestHeaders.Authorization = new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", "token");

        var request = new { bookingCode = "HF-001", rating = 5, comment = "Test" };
        var content = new StringContent(JsonSerializer.Serialize(request), System.Text.Encoding.UTF8, "application/json");

        // Act
        var response = await _client.PostAsync("/api/feedback", content);

        // Assert
        Assert.Equal(HttpStatusCode.ServiceUnavailable, response.StatusCode);
    }

    [Fact]
    public async Task BookingServiceUnavailable_Returns503()
    {
        // Arrange
        _factory.IdentityClient.SetToken("customer-token", 42, "CUSTOMER", "Customer A", "a@example.com", null);
        _factory.BookingClient.SetUnavailable();

        _client.DefaultRequestHeaders.Authorization = new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", "customer-token");

        var request = new { bookingCode = "HF-001", rating = 5, comment = "Test" };
        var content = new StringContent(JsonSerializer.Serialize(request), System.Text.Encoding.UTF8, "application/json");

        // Act
        var response = await _client.PostAsync("/api/feedback", content);

        // Assert
        Assert.Equal(HttpStatusCode.ServiceUnavailable, response.StatusCode);
    }

    [Fact]
    public async Task SuccessfulCreation_PersistsFeedback()
    {
        // Arrange
        _factory.IdentityClient.SetToken("customer-token", 42, "CUSTOMER", "Test Customer", "customer@example.com", "+1234567890");
        _factory.BookingClient.SetBooking("HF-001", "Plumbing Repair", "COMPLETED", "PAID");

        _client.DefaultRequestHeaders.Authorization = new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", "customer-token");

        var request = new { bookingCode = "HF-001", rating = 5, comment = "Excellent service." };
        var content = new StringContent(JsonSerializer.Serialize(request), System.Text.Encoding.UTF8, "application/json");

        // Act
        var response = await _client.PostAsync("/api/feedback", content);

        // Assert
        Assert.Equal(HttpStatusCode.Created, response.StatusCode);

        // Verify feedback is in database
        using var scope = _factory.Services.CreateScope();
        var dbContext = scope.ServiceProvider.GetRequiredService<FeedbackDbContext>();
        var feedback = dbContext.Feedbacks.FirstOrDefault(f => f.BookingCode == "HF-001");
        Assert.NotNull(feedback);
        Assert.Equal(42, feedback.CustomerId);
        Assert.Equal("Plumbing Repair", feedback.ServiceNameSnapshot);
        Assert.Equal(5, feedback.Rating);
        Assert.Equal("Excellent service.", feedback.Comment);
        Assert.Equal(DateTimeKind.Utc, feedback.CreatedAt.Kind);
    }

    [Fact]
    public async Task ResponseDoesNotExposePrivateData()
    {
        // Arrange
        _factory.IdentityClient.SetToken("customer-token", 42, "CUSTOMER", "Test Customer", "customer@example.com", "+1234567890");
        _factory.BookingClient.SetBooking("HF-001", "Plumbing Repair", "COMPLETED", "PAID");

        _client.DefaultRequestHeaders.Authorization = new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", "customer-token");

        var request = new { bookingCode = "HF-001", rating = 5, comment = "Test" };
        var content = new StringContent(JsonSerializer.Serialize(request), System.Text.Encoding.UTF8, "application/json");

        // Act
        var response = await _client.PostAsync("/api/feedback", content);

        // Assert
        Assert.Equal(HttpStatusCode.Created, response.StatusCode);
        var responseBody = await response.Content.ReadAsStringAsync();
        Assert.DoesNotContain("customer@example.com", responseBody);
        Assert.DoesNotContain("+1234567890", responseBody);
        Assert.DoesNotContain("customer-token", responseBody);
    }
}

/// <summary>
/// Custom WebApplicationFactory for Feedback API tests.
/// </summary>
public class FeedbackApiFactory : WebApplicationFactory<Program>
{
    public FakeIdentityClient IdentityClient { get; } = new();
    public FakeBookingClient BookingClient { get; } = new();
    private readonly string _dbPath;

    public FeedbackApiFactory()
    {
        _dbPath = Path.Combine(Path.GetTempPath(), $"feedback_test_{Guid.NewGuid():N}.db");
    }

    protected override void ConfigureWebHost(IWebHostBuilder builder)
    {
        builder.ConfigureServices(services =>
        {
            // Remove the real DbContext registration
            var descriptor = services.SingleOrDefault(d => d.ServiceType == typeof(DbContextOptions<FeedbackDbContext>));
            if (descriptor != null)
                services.Remove(descriptor);

            // Add DbContext with temporary SQLite database
            services.AddDbContext<FeedbackDbContext>(options =>
            {
                options.UseSqlite($"Data Source={_dbPath}");
            });

            // Replace HTTP clients with fakes
            services.AddSingleton<IIdentityClient>(IdentityClient);
            services.AddSingleton<IBookingClient>(BookingClient);

            // Register feedback business service
            services.AddScoped<IFeedbackService, FeedbackService>();

            // Add controllers (WebApplicationFactory doesn't call AddControllers by default)
            services.AddControllers();
        });

        builder.ConfigureAppConfiguration((context, config) =>
        {
            config.AddInMemoryCollection(new Dictionary<string, string?>
            {
                ["Feedback:DatabasePath"] = _dbPath
            });
        });

        // Ensure database schema exists
        builder.Configure((context, app) =>
        {
            using var scope = app.ApplicationServices.CreateScope();
            var db = scope.ServiceProvider.GetRequiredService<FeedbackDbContext>();
            db.Database.EnsureCreated();

            app.UseRouting();
            app.UseEndpoints(endpoints => endpoints.MapControllers());
        });
    }

    protected override void Dispose(bool disposing)
    {
        base.Dispose(disposing);
        try
        {
            File.Delete(_dbPath);
        }
        catch
        {
            // Ignore cleanup errors
        }
    }
}

/// <summary>
/// Fake Identity client for tests.
/// </summary>
public sealed class FakeIdentityClient : IIdentityClient
{
    private record IdentityData(int AccountId, string Role, string FullName, string Email, string? Phone);
    private readonly Dictionary<string, IdentityData> _identities = new();
    private bool _throwUnauthorized = false;
    private bool _throwUnavailable = false;

    public void SetToken(string token, int accountId, string role, string fullName, string email, string? phone)
    {
        _identities[token] = new IdentityData(accountId, role, fullName, email, phone);
        _throwUnauthorized = false;
        _throwUnavailable = false;
    }

    public void SetUnauthorized()
    {
        _throwUnauthorized = true;
    }

    public void SetUnavailable()
    {
        _throwUnavailable = true;
    }

    public Task<IdentityVerifyResponse> VerifyTokenAsync(string token, CancellationToken cancellationToken = default)
    {
        if (_throwUnavailable)
            throw new IdentityUnavailableException("Service unavailable");

        if (_throwUnauthorized)
            throw new IdentityUnauthorizedException("Unauthorized");

        if (!_identities.TryGetValue(token, out var data))
        {
            throw new IdentityUnauthorizedException("Unknown token");
        }

        return Task.FromResult(new IdentityVerifyResponse
        {
            AccountId = data.AccountId,
            Role = data.Role,
            FullName = data.FullName,
            Email = data.Email,
            Phone = data.Phone
        });
    }
}

/// <summary>
/// Fake Booking client for tests.
/// </summary>
public sealed class FakeBookingClient : IBookingClient
{
    private string _bookingCode = "HF-001";
    private string _serviceName = "Plumbing Repair";
    private string _status = "COMPLETED";
    private string _paymentStatus = "PAID";
    private bool _throwUnauthorized = false;
    private bool _throwForbidden = false;
    private bool _throwNotFound = false;
    private bool _throwUnavailable = false;

    public void SetBooking(string bookingCode, string serviceName, string status, string paymentStatus)
    {
        _bookingCode = bookingCode;
        _serviceName = serviceName;
        _status = status;
        _paymentStatus = paymentStatus;
        _throwUnauthorized = false;
        _throwForbidden = false;
        _throwNotFound = false;
        _throwUnavailable = false;
    }

    public void SetUnauthorized() => _throwUnauthorized = true;
    public void SetForbidden() => _throwForbidden = true;
    public void SetNotFound() => _throwNotFound = true;
    public void SetUnavailable() => _throwUnavailable = true;

    public Task<BookingTrackResponse> GetBookingAsync(string bookingCode, string token, CancellationToken cancellationToken = default)
    {
        if (_throwUnavailable)
            throw new BookingUnavailableException("Service unavailable");

        if (_throwUnauthorized)
            throw new BookingUnauthorizedException("Unauthorized");

        if (_throwForbidden)
            throw new BookingForbiddenException("Forbidden");

        if (_throwNotFound)
            throw new BookingNotFoundException("Not found");

        return Task.FromResult(new BookingTrackResponse
        {
            BookingCode = _bookingCode,
            ServiceName = _serviceName,
            Status = _status,
            PaymentStatus = _paymentStatus
        });
    }
}
