namespace HomeFix.Feedback.Api.Clients;

using System.Net;
using System.Text.Json;
using System.Text.Json.Serialization;

/// <summary>
/// Response from Identity &amp; Access service /auth/verify endpoint.
/// </summary>
public sealed class IdentityVerifyResponse
{
    [JsonPropertyName("account_id")]
    public int AccountId { get; set; }

    [JsonPropertyName("role")]
    public string Role { get; set; } = string.Empty;

    [JsonPropertyName("full_name")]
    public string FullName { get; set; } = string.Empty;

    [JsonPropertyName("email")]
    public string Email { get; set; } = string.Empty;

    [JsonPropertyName("phone")]
    public string? Phone { get; set; }
}

/// <summary>
/// Response from Booking Management service /repair-requests/{booking_code} endpoint.
/// </summary>
public sealed class BookingTrackResponse
{
    [JsonPropertyName("booking_code")]
    public string BookingCode { get; set; } = string.Empty;

    [JsonPropertyName("service_name")]
    public string ServiceName { get; set; } = string.Empty;

    [JsonPropertyName("status")]
    public string Status { get; set; } = string.Empty;

    [JsonPropertyName("payment_status")]
    public string PaymentStatus { get; set; } = string.Empty;
}

/// <summary>
/// Client for verifying identity tokens through the Identity &amp; Access service.
/// </summary>
public interface IIdentityClient
{
    Task<IdentityVerifyResponse> VerifyTokenAsync(string token, CancellationToken cancellationToken = default);
}

/// <summary>
/// Client for verifying booking ownership and status through the Booking Management service.
/// </summary>
public interface IBookingClient
{
    Task<BookingTrackResponse> GetBookingAsync(string bookingCode, string token, CancellationToken cancellationToken = default);
}

/// <summary>
/// Exception thrown when Identity service returns 401 Unauthorized.
/// </summary>
public sealed class IdentityUnauthorizedException : Exception
{
    public IdentityUnauthorizedException(string message) : base(message) { }
}

/// <summary>
/// Exception thrown when Identity service is unavailable.
/// </summary>
public sealed class IdentityUnavailableException : Exception
{
    public IdentityUnavailableException(string message) : base(message) { }
}

/// <summary>
/// Exception thrown when Booking service returns 401 Unauthorized.
/// </summary>
public sealed class BookingUnauthorizedException : Exception
{
    public BookingUnauthorizedException(string message) : base(message) { }
}

/// <summary>
/// Exception thrown when Booking service returns 403 Forbidden.
/// </summary>
public sealed class BookingForbiddenException : Exception
{
    public BookingForbiddenException(string message) : base(message) { }
}

/// <summary>
/// Exception thrown when Booking service returns 404 Not Found.
/// </summary>
public sealed class BookingNotFoundException : Exception
{
    public BookingNotFoundException(string message) : base(message) { }
}

/// <summary>
/// Exception thrown when Booking service is unavailable.
/// </summary>
public sealed class BookingUnavailableException : Exception
{
    public BookingUnavailableException(string message) : base(message) { }
}

/// <summary>
/// Client for verifying identity tokens through the Identity &amp; Access service.
/// </summary>
public sealed class IdentityClient : IIdentityClient
{
    private readonly HttpClient _httpClient;
    private readonly string _baseUrl;

    public IdentityClient(HttpClient httpClient, string baseUrl)
    {
        _httpClient = httpClient;
        _baseUrl = baseUrl;
    }

    public async Task<IdentityVerifyResponse> VerifyTokenAsync(string token, CancellationToken cancellationToken = default)
    {
        var request = new HttpRequestMessage(HttpMethod.Get, "/auth/verify");
        request.Headers.Authorization = new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", token);

        HttpResponseMessage response;
        try
        {
            response = await _httpClient.SendAsync(request, cancellationToken).ConfigureAwait(false);
        }
        catch (HttpRequestException)
        {
            if (cancellationToken.IsCancellationRequested) throw;
            throw new IdentityUnavailableException("Identity & Access Service could not be reached.");
        }
        catch (OperationCanceledException)
        {
            if (cancellationToken.IsCancellationRequested) throw;
            throw new IdentityUnavailableException("Identity & Access Service request timed out.");
        }

        if (response.StatusCode == HttpStatusCode.Unauthorized)
        {
            throw new IdentityUnauthorizedException("The access token is missing, invalid, or expired.");
        }

        if (!response.IsSuccessStatusCode)
        {
            throw new IdentityUnavailableException("Identity & Access Service is unavailable.");
        }

        var json = await response.Content.ReadAsStringAsync(cancellationToken).ConfigureAwait(false);

        IdentityVerifyResponse? data;
        try
        {
            data = JsonSerializer.Deserialize<IdentityVerifyResponse>(json);
        }
        catch (JsonException)
        {
            throw new IdentityUnavailableException("Identity & Access Service returned invalid JSON.");
        }

        if (data == null || data.AccountId <= 0 || string.IsNullOrWhiteSpace(data.Role))
        {
            throw new IdentityUnavailableException("Identity & Access Service returned invalid data.");
        }

        return data;
    }
}

/// <summary>
/// Client for verifying booking ownership and status through the Booking Management service.
/// </summary>
public sealed class BookingClient : IBookingClient
{
    private readonly HttpClient _httpClient;
    private readonly string _baseUrl;

    public BookingClient(HttpClient httpClient, string baseUrl)
    {
        _httpClient = httpClient;
        _baseUrl = baseUrl;
    }

    public async Task<BookingTrackResponse> GetBookingAsync(string bookingCode, string token, CancellationToken cancellationToken = default)
    {
        var request = new HttpRequestMessage(HttpMethod.Get, $"/repair-requests/{bookingCode}");
        request.Headers.Authorization = new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", token);

        HttpResponseMessage response;
        try
        {
            response = await _httpClient.SendAsync(request, cancellationToken).ConfigureAwait(false);
        }
        catch (HttpRequestException)
        {
            if (cancellationToken.IsCancellationRequested) throw;
            throw new BookingUnavailableException("Booking Management Service could not be reached.");
        }
        catch (OperationCanceledException)
        {
            if (cancellationToken.IsCancellationRequested) throw;
            throw new BookingUnavailableException("Booking Management Service request timed out.");
        }

        if (response.StatusCode == HttpStatusCode.Unauthorized)
        {
            throw new BookingUnauthorizedException("The access token is missing, invalid, or expired.");
        }

        if (response.StatusCode == HttpStatusCode.Forbidden)
        {
            throw new BookingForbiddenException("This booking belongs to another customer.");
        }

        if (response.StatusCode == HttpStatusCode.NotFound)
        {
            throw new BookingNotFoundException("Booking does not exist.");
        }

        if (!response.IsSuccessStatusCode)
        {
            throw new BookingUnavailableException("Booking Management Service is unavailable.");
        }

        var json = await response.Content.ReadAsStringAsync(cancellationToken).ConfigureAwait(false);

        BookingTrackResponse? data;
        try
        {
            data = JsonSerializer.Deserialize<BookingTrackResponse>(json);
        }
        catch (JsonException)
        {
            throw new BookingUnavailableException("Booking Management Service returned invalid JSON.");
        }

        if (data == null || string.IsNullOrWhiteSpace(data.BookingCode))
        {
            throw new BookingUnavailableException("Booking Management Service returned invalid data.");
        }

        return data;
    }
}
