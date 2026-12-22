using System.Net;
using HomeFix.Feedback.Api.Clients;

namespace HomeFix.Feedback.Tests.Clients;

public class IdentityClientTests
{
    private const string ValidToken = "valid.jwt.token";
    private const string BaseUrl = "http://127.0.0.1:5003";

    private static IdentityClient CreateClient(HttpMessageHandler handler)
    {
        var httpClient = new HttpClient(handler) { BaseAddress = new Uri(BaseUrl) };
        return new IdentityClient(httpClient, BaseUrl);
    }

    [Fact]
    public async Task ValidToken_ReturnsAccountInformation()
    {
        // Arrange
        var handler = new MockHttpMessageHandler((request) =>
        {
            Assert.Equal(HttpMethod.Get, request.Method);
            Assert.Equal("/auth/verify", request.RequestUri?.PathAndQuery);
            Assert.Equal($"Bearer {ValidToken}", request.Headers.Authorization?.ToString());

            var response = new HttpResponseMessage(HttpStatusCode.OK)
            {
                Content = new StringContent("""
                    {
                        "account_id": 42,
                        "role": "CUSTOMER",
                        "full_name": "Test Customer",
                        "email": "customer@example.com",
                        "phone": "+1234567890"
                    }
                    """)
            };
            return Task.FromResult(response);
        });

        var client = CreateClient(handler);

        // Act
        var result = await client.VerifyTokenAsync(ValidToken);

        // Assert
        Assert.Equal(42, result.AccountId);
        Assert.Equal("CUSTOMER", result.Role);
        Assert.Equal("Test Customer", result.FullName);
        Assert.Equal("customer@example.com", result.Email);
        Assert.Equal("+1234567890", result.Phone);
    }

    [Fact]
    public async Task AuthorizationHeader_ContainsOriginalBearerToken()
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
                        "account_id": 1,
                        "role": "CUSTOMER",
                        "full_name": "User",
                        "email": "user@example.com"
                    }
                    """)
            };
            return Task.FromResult(response);
        });

        var client = CreateClient(handler);

        // Act
        await client.VerifyTokenAsync("my-custom-jwt-token-123");

        // Assert
        Assert.Equal("Bearer my-custom-jwt-token-123", capturedAuth);
    }

    [Fact]
    public async Task CallsGetAuthVerifyEndpoint()
    {
        // Arrange
        string? capturedPath = null;
        var handler = new MockHttpMessageHandler((request) =>
        {
            capturedPath = request.RequestUri?.PathAndQuery;
            var response = new HttpResponseMessage(HttpStatusCode.OK)
            {
                Content = new StringContent("""
                    {
                        "account_id": 1,
                        "role": "CUSTOMER",
                        "full_name": "User",
                        "email": "user@example.com"
                    }
                    """)
            };
            return Task.FromResult(response);
        });

        var client = CreateClient(handler);

        // Act
        await client.VerifyTokenAsync("token");

        // Assert
        Assert.Equal("/auth/verify", capturedPath);
    }

    [Fact]
    public async Task Http401_IsHandledAsUnauthorized()
    {
        // Arrange
        var handler = new MockHttpMessageHandler((request) =>
        {
            var response = new HttpResponseMessage(HttpStatusCode.Unauthorized)
            {
                Content = new StringContent("""{"error":{"code":"IDENTITY_UNAUTHORIZED","message":"Invalid token"}}""")
            };
            return Task.FromResult(response);
        });

        var client = CreateClient(handler);

        // Act & Assert
        var ex = await Assert.ThrowsAsync<IdentityUnauthorizedException>(() =>
            client.VerifyTokenAsync("bad-token"));
    }

    [Fact]
    public async Task Http500_IsHandledAsServiceUnavailable()
    {
        // Arrange
        var handler = new MockHttpMessageHandler((request) =>
        {
            var response = new HttpResponseMessage(HttpStatusCode.InternalServerError);
            return Task.FromResult(response);
        });

        var client = CreateClient(handler);

        // Act & Assert
        var ex = await Assert.ThrowsAsync<IdentityUnavailableException>(() =>
            client.VerifyTokenAsync("token"));
    }

    [Fact]
    public async Task InvalidJson_IsHandledSafely()
    {
        // Arrange
        var handler = new MockHttpMessageHandler((request) =>
        {
            var response = new HttpResponseMessage(HttpStatusCode.OK)
            {
                Content = new StringContent("not valid json{{{")
            };
            return Task.FromResult(response);
        });

        var client = CreateClient(handler);

        // Act & Assert
        var ex = await Assert.ThrowsAsync<IdentityUnavailableException>(() =>
            client.VerifyTokenAsync("token"));
    }

    [Fact]
    public async Task MissingRequiredFields_IsHandledSafely()
    {
        // Arrange
        var handler = new MockHttpMessageHandler((request) =>
        {
            var response = new HttpResponseMessage(HttpStatusCode.OK)
            {
                Content = new StringContent("""{"role":"CUSTOMER"}""")
            };
            return Task.FromResult(response);
        });

        var client = CreateClient(handler);

        // Act & Assert
        var ex = await Assert.ThrowsAsync<IdentityUnavailableException>(() =>
            client.VerifyTokenAsync("token"));
    }

    [Fact]
    public async Task ConnectionFailure_IsHandledAsServiceUnavailable()
    {
        // Arrange
        var handler = new MockHttpMessageHandler((request) =>
        {
            throw new HttpRequestException("Connection refused");
        });

        var client = CreateClient(handler);

        // Act & Assert
        var ex = await Assert.ThrowsAsync<IdentityUnavailableException>(() =>
            client.VerifyTokenAsync("token"));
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
        var ex = await Assert.ThrowsAsync<IdentityUnavailableException>(() =>
            client.VerifyTokenAsync("token"));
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
