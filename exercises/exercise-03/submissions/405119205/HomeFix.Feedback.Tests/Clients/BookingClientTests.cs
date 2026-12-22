using System.Net;
using HomeFix.Feedback.Api.Clients;

namespace HomeFix.Feedback.Tests.Clients;

public class BookingClientTests
{
    private const string ValidToken = "valid.jwt.token";
    private const string BaseUrl = "http://127.0.0.1:5002";
    private const string BookingCode = "HF-001";

    private static BookingClient CreateClient(HttpMessageHandler handler)
    {
        var httpClient = new HttpClient(handler) { BaseAddress = new Uri(BaseUrl) };
        return new BookingClient(httpClient, BaseUrl);
    }

    [Fact]
    public async Task ValidBookingResponse_IsDeserializedCorrectly()
    {
        // Arrange
        var handler = new MockHttpMessageHandler((request) =>
        {
            var response = new HttpResponseMessage(HttpStatusCode.OK)
            {
                Content = new StringContent("""
                    {
                        "booking_code": "HF-001",
                        "service_name": "Plumbing Repair",
                        "status": "COMPLETED",
                        "payment_status": "PAID"
                    }
                    """)
            };
            return Task.FromResult(response);
        });

        var client = CreateClient(handler);

        // Act
        var result = await client.GetBookingAsync(BookingCode, ValidToken);

        // Assert
        Assert.Equal("HF-001", result.BookingCode);
        Assert.Equal("Plumbing Repair", result.ServiceName);
        Assert.Equal("COMPLETED", result.Status);
        Assert.Equal("PAID", result.PaymentStatus);
    }

    [Fact]
    public async Task OriginalBearerToken_IsForwarded()
    {
        // Arrange
        string? capturedAuth = null;
        var handler = new MockHttpMessageHandler((request) =>
        {
            capturedAuth = request.Headers.Authorization?.ToString();
            var response = new HttpResponseMessage(HttpStatusCode.OK)
            {
                Content = new StringContent("""
                    {
                        "booking_code": "HF-001",
                        "service_name": "Plumbing Repair",
                        "status": "COMPLETED",
                        "payment_status": "PAID"
                    }
                    """)
            };
            return Task.FromResult(response);
        });

        var client = CreateClient(handler);

        // Act
        await client.GetBookingAsync(BookingCode, "my-custom-jwt-token-123");

        // Assert
        Assert.Equal("Bearer my-custom-jwt-token-123", capturedAuth);
    }

    [Fact]
    public async Task CorrectEndpointAndHttpMethod_AreUsed()
    {
        // Arrange
        string? capturedPath = null;
        HttpMethod? capturedMethod = null;
        var handler = new MockHttpMessageHandler((request) =>
        {
            capturedPath = request.RequestUri?.PathAndQuery;
            capturedMethod = request.Method;
            var response = new HttpResponseMessage(HttpStatusCode.OK)
            {
                Content = new StringContent("""
                    {
                        "booking_code": "HF-001",
                        "service_name": "Plumbing Repair",
                        "status": "COMPLETED",
                        "payment_status": "PAID"
                    }
                    """)
            };
            return Task.FromResult(response);
        });

        var client = CreateClient(handler);

        // Act
        await client.GetBookingAsync("HF-999", ValidToken);

        // Assert
        Assert.Equal("/repair-requests/HF-999", capturedPath);
        Assert.Equal(HttpMethod.Get, capturedMethod);
    }

    [Fact]
    public async Task Http401_MapsToUnauthorized()
    {
        // Arrange
        var handler = new MockHttpMessageHandler((request) =>
        {
            var response = new HttpResponseMessage(HttpStatusCode.Unauthorized);
            return Task.FromResult(response);
        });

        var client = CreateClient(handler);

        // Act & Assert
        var ex = await Assert.ThrowsAsync<BookingUnauthorizedException>(() =>
            client.GetBookingAsync(BookingCode, ValidToken));
    }

    [Fact]
    public async Task Http403_MapsToForbidden()
    {
        // Arrange
        var handler = new MockHttpMessageHandler((request) =>
        {
            var response = new HttpResponseMessage(HttpStatusCode.Forbidden);
            return Task.FromResult(response);
        });

        var client = CreateClient(handler);

        // Act & Assert
        var ex = await Assert.ThrowsAsync<BookingForbiddenException>(() =>
            client.GetBookingAsync(BookingCode, ValidToken));
    }

    [Fact]
    public async Task Http404_MapsToNotFound()
    {
        // Arrange
        var handler = new MockHttpMessageHandler((request) =>
        {
            var response = new HttpResponseMessage(HttpStatusCode.NotFound);
            return Task.FromResult(response);
        });

        var client = CreateClient(handler);

        // Act & Assert
        var ex = await Assert.ThrowsAsync<BookingNotFoundException>(() =>
            client.GetBookingAsync(BookingCode, ValidToken));
    }

    [Fact]
    public async Task Http500_MapsToServiceUnavailable()
    {
        // Arrange
        var handler = new MockHttpMessageHandler((request) =>
        {
            var response = new HttpResponseMessage(HttpStatusCode.InternalServerError);
            return Task.FromResult(response);
        });

        var client = CreateClient(handler);

        // Act & Assert
        var ex = await Assert.ThrowsAsync<BookingUnavailableException>(() =>
            client.GetBookingAsync(BookingCode, ValidToken));
    }

    [Fact]
    public async Task InvalidJson_IsHandledSafely()
    {
        // Arrange
        var handler = new MockHttpMessageHandler((request) =>
        {
            var response = new HttpResponseMessage(HttpStatusCode.OK)
            {
                Content = new StringContent("not json!!!")
            };
            return Task.FromResult(response);
        });

        var client = CreateClient(handler);

        // Act & Assert
        var ex = await Assert.ThrowsAsync<BookingUnavailableException>(() =>
            client.GetBookingAsync(BookingCode, ValidToken));
    }

    [Fact]
    public async Task Timeout_IsHandledAsServiceUnavailable()
    {
        // Arrange
        var handler = new MockHttpMessageHandler((request) =>
        {
            throw new TaskCanceledException("Request timed out");
        });

        var client = CreateClient(handler);

        // Act & Assert
        var ex = await Assert.ThrowsAsync<BookingUnavailableException>(() =>
            client.GetBookingAsync(BookingCode, ValidToken));
    }

    private sealed class MockHttpMessageHandler : HttpMessageHandler
    {
        private readonly Func<HttpRequestMessage, Task<HttpResponseMessage>> _send;

        public MockHttpMessageHandler(Func<HttpRequestMessage, Task<HttpResponseMessage>> send)
        {
            _send = send;
        }

        protected override Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken cancellationToken)
        {
            return _send(request);
        }
    }
}
