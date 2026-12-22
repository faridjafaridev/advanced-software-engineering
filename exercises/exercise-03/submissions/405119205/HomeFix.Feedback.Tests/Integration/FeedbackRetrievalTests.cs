using HomeFix.Feedback.Api.DTOs;
using HomeFix.Feedback.Api.Clients;
using HomeFix.Feedback.Api.Data;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using System.Net;
using System.Text.Json;

namespace HomeFix.Feedback.Tests.Integration;

public class FeedbackRetrievalTests : IClassFixture<FeedbackApiFactory>, IAsyncLifetime
{
    private readonly FeedbackApiFactory _factory;
    private readonly HttpClient _client;

    public FeedbackRetrievalTests(FeedbackApiFactory factory)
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

    // ===== GET /api/feedback/my =====

    [Fact]
    public async Task My_GetOwnFeedback_Returns200()
    {
        // Arrange
        _factory.IdentityClient.SetToken("customer-token", 42, "CUSTOMER", "Test Customer", "c@example.com", null);
        _factory.BookingClient.SetBooking("HF-001", "Plumbing Repair", "COMPLETED", "PAID");
        _factory.BookingClient.SetBooking("HF-002", "Electrical Repair", "COMPLETED", "PAID");

        _client.DefaultRequestHeaders.Authorization =
            new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", "customer-token");

        await SubmitFeedback("HF-001", 42, 5, "Great!");
        await SubmitFeedback("HF-002", 42, 4, "Good.");

        // Act
        var response = await _client.GetAsync("/api/feedback/my");

        // Assert
        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        var body = await response.Content.ReadAsStringAsync();
        var items = JsonSerializer.Deserialize<List<MyFeedbackDto>>(body, new JsonSerializerOptions { PropertyNameCaseInsensitive = true });
        Assert.NotNull(items);
        Assert.Equal(2, items.Count);
        Assert.All(items, i => Assert.Equal(42, i.CustomerId));
    }

    [Fact]
    public async Task My_ReturnsOnlyOwnFeedback()
    {
        // Arrange
        _factory.IdentityClient.SetToken("customer-a-token", 42, "CUSTOMER", "Customer A", "a@example.com", null);
        _factory.IdentityClient.SetToken("customer-b-token", 99, "CUSTOMER", "Customer B", "b@example.com", null);
        _factory.BookingClient.SetBooking("HF-001", "Plumbing Repair", "COMPLETED", "PAID");
        _factory.BookingClient.SetBooking("HF-002", "Electrical Repair", "COMPLETED", "PAID");

        _client.DefaultRequestHeaders.Authorization =
            new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", "customer-a-token");

        await SubmitFeedback("HF-001", 42, 5, "A's feedback");
        await SubmitFeedback("HF-002", 99, 3, "B's feedback");

        // Act
        var response = await _client.GetAsync("/api/feedback/my");

        // Assert
        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        var body = await response.Content.ReadAsStringAsync();
        var items = JsonSerializer.Deserialize<List<MyFeedbackDto>>(body, new JsonSerializerOptions { PropertyNameCaseInsensitive = true });
        Assert.NotNull(items);
        Assert.Single(items);
        Assert.Equal(42, items[0].CustomerId);
        Assert.Equal("Plumbing Repair", items[0].ServiceNameSnapshot);
    }

    [Fact]
    public async Task My_DoesNotExposePrivateFields()
    {
        // Arrange
        _factory.IdentityClient.SetToken("customer-token", 42, "CUSTOMER", "Test Customer", "c@example.com", "+1234567890");
        _factory.BookingClient.SetBooking("HF-001", "Plumbing Repair", "COMPLETED", "PAID");

        _client.DefaultRequestHeaders.Authorization =
            new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", "customer-token");

        await SubmitFeedback("HF-001", 42, 5, "Great service");

        // Act
        var response = await _client.GetAsync("/api/feedback/my");

        // Assert
        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        var body = await response.Content.ReadAsStringAsync();
        Assert.DoesNotContain("c@example.com", body);
        Assert.DoesNotContain("+1234567890", body);
        Assert.DoesNotContain("HF-001", body);
    }

    [Fact]
    public async Task My_MissingToken_Returns401()
    {
        // Act
        var response = await _client.GetAsync("/api/feedback/my");

        // Assert
        Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
    }

    [Fact]
    public async Task My_InvalidToken_Returns401()
    {
        // Arrange
        _factory.IdentityClient.SetUnauthorized();
        _client.DefaultRequestHeaders.Authorization =
            new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", "bad-token");

        // Act
        var response = await _client.GetAsync("/api/feedback/my");

        // Assert
        Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
    }

    [Fact]
    public async Task My_AdminRole_Returns403()
    {
        // Arrange
        _factory.IdentityClient.SetToken("admin-token", 1, "ADMIN", "Admin User", "admin@example.com", null);
        _client.DefaultRequestHeaders.Authorization =
            new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", "admin-token");

        // Act
        var response = await _client.GetAsync("/api/feedback/my");

        // Assert
        Assert.Equal(HttpStatusCode.Forbidden, response.StatusCode);
    }

    [Fact]
    public async Task My_ProviderRole_Returns403()
    {
        // Arrange
        _factory.IdentityClient.SetToken("provider-token", 2, "PROVIDER", "Provider User", "provider@example.com", null);
        _client.DefaultRequestHeaders.Authorization =
            new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", "provider-token");

        // Act
        var response = await _client.GetAsync("/api/feedback/my");

        // Assert
        Assert.Equal(HttpStatusCode.Forbidden, response.StatusCode);
    }

    // ===== GET /api/feedback/services =====

    [Fact]
    public async Task Services_PublicAccess_NoToken_Returns200()
    {
        // Arrange
        _factory.BookingClient.SetBooking("HF-001", "Plumbing Repair", "COMPLETED", "PAID");

        // No token set

        await SubmitFeedback("HF-001", 42, 5, "Great!");

        // Act
        var response = await _client.GetAsync("/api/feedback/services?serviceName=Plumbing%20Repair");

        // Assert
        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
    }

    [Fact]
    public async Task Services_ReturnsCorrectAverageRating()
    {
        // Arrange
        _factory.BookingClient.SetBooking("HF-001", "Plumbing Repair", "COMPLETED", "PAID");

        await SubmitFeedback("HF-001", 42, 5, "Great!");
        await SubmitFeedback("HF-002", 42, 3, "OK.");
        await SubmitFeedback("HF-003", 42, 4, "Good.");

        // Act
        var response = await _client.GetAsync("/api/feedback/services?serviceName=Plumbing%20Repair");

        // Assert
        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        var body = await response.Content.ReadAsStringAsync();
        var result = JsonSerializer.Deserialize<ServiceFeedbackResponse>(body, new JsonSerializerOptions { PropertyNameCaseInsensitive = true });
        Assert.NotNull(result);
        Assert.Equal(3, result.TotalReviews);
        Assert.Equal(4.0, result.AverageRating);
    }

    [Fact]
    public async Task Services_ReturnsCorrectRatingDistribution()
    {
        // Arrange
        _factory.BookingClient.SetBooking("HF-001", "Plumbing Repair", "COMPLETED", "PAID");

        await SubmitFeedback("HF-001", 42, 5, "5");
        await SubmitFeedback("HF-002", 42, 5, "5");
        await SubmitFeedback("HF-003", 42, 4, "4");
        await SubmitFeedback("HF-004", 42, 3, "3");
        await SubmitFeedback("HF-005", 42, 1, "1");

        // Act
        var response = await _client.GetAsync("/api/feedback/services?serviceName=Plumbing%20Repair");

        // Assert
        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        var body = await response.Content.ReadAsStringAsync();
        var result = JsonSerializer.Deserialize<ServiceFeedbackResponse>(body, new JsonSerializerOptions { PropertyNameCaseInsensitive = true });
        Assert.NotNull(result);
        Assert.Equal(5, result.TotalReviews);
        Assert.Equal(2, result.RatingDistribution.FiveStars);
        Assert.Equal(1, result.RatingDistribution.FourStars);
        Assert.Equal(1, result.RatingDistribution.ThreeStars);
        Assert.Equal(0, result.RatingDistribution.TwoStars);
        Assert.Equal(1, result.RatingDistribution.OneStar);
    }

    [Fact]
    public async Task Services_NoMatchingFeedback_ReturnsZeroStatistics()
    {
        // Arrange
        // No feedback submitted

        // Act
        var response = await _client.GetAsync("/api/feedback/services?serviceName=Nonexistent%20Service");

        // Assert
        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        var body = await response.Content.ReadAsStringAsync();
        var result = JsonSerializer.Deserialize<ServiceFeedbackResponse>(body, new JsonSerializerOptions { PropertyNameCaseInsensitive = true });
        Assert.NotNull(result);
        Assert.Equal(0, result.TotalReviews);
        Assert.Equal(0, result.AverageRating);
        Assert.Equal(0, result.RatingDistribution.FiveStars);
        Assert.Equal(0, result.RatingDistribution.FourStars);
        Assert.Equal(0, result.RatingDistribution.ThreeStars);
        Assert.Equal(0, result.RatingDistribution.TwoStars);
        Assert.Equal(0, result.RatingDistribution.OneStar);
        Assert.Equal(0, result.TotalPages);
        Assert.Empty(result.Feedback);
    }

    [Fact]
    public async Task Services_MissingServiceName_Returns400()
    {
        // Act
        var response = await _client.GetAsync("/api/feedback/services");

        // Assert
        Assert.Equal(HttpStatusCode.BadRequest, response.StatusCode);
    }

    [Fact]
    public async Task Services_InvalidPage_Returns400()
    {
        // Arrange
        _factory.BookingClient.SetBooking("HF-001", "Plumbing Repair", "COMPLETED", "PAID");
        await SubmitFeedback("HF-001", 42, 5, "Great!");

        // Act
        var response = await _client.GetAsync("/api/feedback/services?serviceName=Plumbing%20Repair&page=0");

        // Assert
        Assert.Equal(HttpStatusCode.BadRequest, response.StatusCode);
    }

    [Fact]
    public async Task Services_InvalidPageSize_Returns400()
    {
        // Arrange
        _factory.BookingClient.SetBooking("HF-001", "Plumbing Repair", "COMPLETED", "PAID");
        await SubmitFeedback("HF-001", 42, 5, "Great!");

        // Act
        var response = await _client.GetAsync("/api/feedback/services?serviceName=Plumbing%20Repair&pageSize=0");

        // Assert
        Assert.Equal(HttpStatusCode.BadRequest, response.StatusCode);
    }

    [Fact]
    public async Task Services_PageSizeOver100_Returns400()
    {
        // Arrange
        _factory.BookingClient.SetBooking("HF-001", "Plumbing Repair", "COMPLETED", "PAID");
        await SubmitFeedback("HF-001", 42, 5, "Great!");

        // Act
        var response = await _client.GetAsync("/api/feedback/services?serviceName=Plumbing%20Repair&pageSize=101");

        // Assert
        Assert.Equal(HttpStatusCode.BadRequest, response.StatusCode);
    }

    // ===== Pagination =====

   [Fact]
    public async Task Services_Pagination_ReturnsCorrectPages()
    {
    // Arrange
    _factory.BookingClient.SetBooking(
        "HF-001",
        "Plumbing Repair",
        "COMPLETED",
        "PAID");

    // Seed 25 feedback records with ratings 1-5 cycling
    for (int i = 1; i <= 25; i++)
    {
        var rating = ((i - 1) % 5) + 1;
        await SubmitFeedback($"HF-{i:D4}", 42, rating, $"Review {i}");
    }

    var jsonOptions = new JsonSerializerOptions
    {
        PropertyNameCaseInsensitive = true
    };

    // Act - Page 1
    var response1 = await _client.GetAsync(
        "/api/feedback/services?serviceName=Plumbing%20Repair&page=1&pageSize=10");

    // Act - Page 2
    var response2 = await _client.GetAsync(
        "/api/feedback/services?serviceName=Plumbing%20Repair&page=2&pageSize=10");

    // Act - Page 3
    var response3 = await _client.GetAsync(
        "/api/feedback/services?serviceName=Plumbing%20Repair&page=3&pageSize=10");

    // Assert - HTTP status codes
    Assert.Equal(HttpStatusCode.OK, response1.StatusCode);
    Assert.Equal(HttpStatusCode.OK, response2.StatusCode);
    Assert.Equal(HttpStatusCode.OK, response3.StatusCode);

    // Deserialize responses and handle possible null results
    var body1 = await response1.Content.ReadAsStringAsync();
    var result1 = JsonSerializer.Deserialize<ServiceFeedbackResponse>(
        body1,
        jsonOptions)
        ?? throw new InvalidOperationException(
            "Failed to deserialize page 1 response.");

    var body2 = await response2.Content.ReadAsStringAsync();
    var result2 = JsonSerializer.Deserialize<ServiceFeedbackResponse>(
        body2,
        jsonOptions)
        ?? throw new InvalidOperationException(
            "Failed to deserialize page 2 response.");

    var body3 = await response3.Content.ReadAsStringAsync();
    var result3 = JsonSerializer.Deserialize<ServiceFeedbackResponse>(
        body3,
        jsonOptions)
        ?? throw new InvalidOperationException(
            "Failed to deserialize page 3 response.");

    // Assert - Number of entries per page
    Assert.Equal(10, result1.Feedback.Count);
    Assert.Equal(10, result2.Feedback.Count);
    Assert.Equal(5, result3.Feedback.Count);

    // Aggregates must be the same across pages
    Assert.Equal(25, result1.TotalReviews);
    Assert.Equal(25, result2.TotalReviews);
    Assert.Equal(25, result3.TotalReviews);

    Assert.Equal(3, result1.TotalPages);
    Assert.Equal(3, result2.TotalPages);
    Assert.Equal(3, result3.TotalPages);

    // Different entries on each page
    Assert.NotEqual(
        result1.Feedback.First().Id,
        result2.Feedback.First().Id);

    Assert.NotEqual(
        result2.Feedback.First().Id,
        result3.Feedback.First().Id);

    // No overlapping IDs across pages
    var allIds = result1.Feedback.Select(f => f.Id)
        .Concat(result2.Feedback.Select(f => f.Id))
        .Concat(result3.Feedback.Select(f => f.Id))
        .ToList();

    Assert.Equal(25, allIds.Count);
    Assert.Equal(25, allIds.Distinct().Count());
}

    // ===== Helpers =====

    private async Task SubmitFeedback(string bookingCode, int customerId, int rating, string comment)
    {
        _factory.IdentityClient.SetToken($"token-{customerId}", customerId, "CUSTOMER", $"Customer {customerId}", $"{customerId}@example.com", null);
        _factory.BookingClient.SetBooking(bookingCode, "Plumbing Repair", "COMPLETED", "PAID");

        var client = _factory.CreateClient();
        client.DefaultRequestHeaders.Authorization =
            new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", $"token-{customerId}");

        var request = new { bookingCode, rating, comment };
        var content = new StringContent(JsonSerializer.Serialize(request), System.Text.Encoding.UTF8, "application/json");
        await client.PostAsync("/api/feedback", content);
    }
}

/// <summary>
/// DTO for "my feedback" response entries.
/// </summary>
public sealed class MyFeedbackDto
{
    public int Id { get; set; }
    public int CustomerId { get; set; }
    public string ServiceNameSnapshot { get; set; } = string.Empty;
    public int Rating { get; set; }
    public string? Comment { get; set; }
    public DateTime CreatedAt { get; set; }
}

/// <summary>
/// DTO for public service feedback response.
/// </summary>
public sealed class ServiceFeedbackResponse
{
    public string ServiceName { get; set; } = string.Empty;
    public double AverageRating { get; set; }
    public int TotalReviews { get; set; }
    public RatingDistribution RatingDistribution { get; set; } = new();
    public int Page { get; set; }
    public int PageSize { get; set; }
    public int TotalPages { get; set; }
    public List<PublicFeedbackDto> Feedback { get; set; } = new();
}

/// <summary>
/// Rating distribution DTO.
/// </summary>
public sealed class RatingDistribution
{
    public int OneStar { get; set; }
    public int TwoStars { get; set; }
    public int ThreeStars { get; set; }
    public int FourStars { get; set; }
    public int FiveStars { get; set; }
}

/// <summary>
/// Public feedback entry DTO (no private fields).
/// </summary>
public sealed class PublicFeedbackDto
{
    public int Id { get; set; }
    public int Rating { get; set; }
    public string? Comment { get; set; }
    public DateTime CreatedAt { get; set; }
}
