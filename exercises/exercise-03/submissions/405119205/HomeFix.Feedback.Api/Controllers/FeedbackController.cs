namespace HomeFix.Feedback.Api.Controllers;

using HomeFix.Feedback.Api.DTOs;
using HomeFix.Feedback.Api.Clients;
using HomeFix.Feedback.Api.Services;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

/// <summary>
/// Feedback controller for creating and retrieving feedback.
/// </summary>
[ApiController]
[Route("api/feedback")]
public sealed class FeedbackController : ControllerBase
{
    private readonly IFeedbackService _feedbackService;
    private readonly FeedbackStatisticsService _statisticsService;

    public FeedbackController(
        IFeedbackService feedbackService,
        FeedbackStatisticsService statisticsService)
    {
        _feedbackService = feedbackService;
        _statisticsService = statisticsService;
    }

    /// <summary>
    /// Creates feedback for a completed booking.
    /// </summary>
    [HttpPost]
    [ProducesResponseType(typeof(FeedbackDto), StatusCodes.Status201Created)]
    public async Task<IActionResult> CreateFeedback(
        [FromBody] CreateFeedbackRequest request,
        CancellationToken cancellationToken = default)
    {
        // Extract Bearer token from Authorization header
        var authHeader = Request.Headers.Authorization.ToString();
        if (string.IsNullOrEmpty(authHeader) || !authHeader.StartsWith("Bearer ", StringComparison.OrdinalIgnoreCase))
        {
            return Unauthorized(new { error = "IDENTITY_UNAUTHORIZED", message = "A Bearer access token is required." });
        }

        var token = authHeader.Substring("Bearer ".Length).Trim();

        try
        {
            var dto = await _feedbackService.CreateFeedbackAsync(token, request, cancellationToken);
            return CreatedAtAction(nameof(CreateFeedback), new { id = dto.Id }, dto);
        }
        catch (IdentityUnauthorizedException)
        {
            return Unauthorized(new { error = "IDENTITY_UNAUTHORIZED", message = "The access token is missing, invalid, or expired." });
        }
        catch (ForbiddenFeedbackException)
        {
            return StatusCode(403, new { error = "FORBIDDEN", message = "Only customers can submit feedback." });
        }
        catch (IdentityUnavailableException)
        {
            return StatusCode(503, new { error = "IDENTITY_UNAVAILABLE", message = "Identity & Access Service is unavailable." });
        }
        catch (BookingUnauthorizedException)
        {
            return Unauthorized(new { error = "BOOKING_UNAUTHORIZED", message = "The access token is missing, invalid, or expired." });
        }
        catch (BookingForbiddenException)
        {
            return StatusCode(403, new { error = "BOOKING_FORBIDDEN", message = "This booking belongs to another customer." });
        }
        catch (BookingNotFoundException)
        {
            return NotFound(new { error = "BOOKING_NOT_FOUND", message = "Booking does not exist." });
        }
        catch (BookingNotCompletedException)
        {
            return Conflict(new { error = "BOOKING_NOT_COMPLETED", message = "Feedback is only allowed for completed bookings." });
        }
        catch (DuplicateFeedbackException)
        {
            return Conflict(new { error = "DUPLICATE_FEEDBACK", message = "Feedback already exists for this booking." });
        }
        catch (BookingUnavailableException)
        {
            return StatusCode(503, new { error = "BOOKING_UNAVAILABLE", message = "Booking Management Service is unavailable." });
        }
        catch (DbUpdateException ex) when (IsUniqueConstraintViolation(ex))
        {
            return Conflict(new { error = "DUPLICATE_FEEDBACK", message = "Feedback already exists for this booking." });
        }
    }

    /// <summary>
    /// Retrieves feedback belonging to the authenticated customer.
    /// </summary>
    [HttpGet("my")]
    [ProducesResponseType(typeof(List<MyFeedbackDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> GetMyFeedback(
        CancellationToken cancellationToken = default)
    {
        // Extract Bearer token from Authorization header
        var authHeader = Request.Headers.Authorization.ToString();
        if (string.IsNullOrEmpty(authHeader) || !authHeader.StartsWith("Bearer ", StringComparison.OrdinalIgnoreCase))
        {
            return Unauthorized(new { error = "IDENTITY_UNAUTHORIZED", message = "A Bearer access token is required." });
        }

        var token = authHeader.Substring("Bearer ".Length).Trim();

        try
        {
            var identity = await _feedbackService.VerifyIdentityAsync(token, cancellationToken);

            if (!string.Equals(identity.Role, "CUSTOMER", StringComparison.OrdinalIgnoreCase))
            {
                return StatusCode(403, new { error = "FORBIDDEN", message = "Only customers can retrieve their feedback." });
            }

            var feedback = await _feedbackService.GetMyFeedbackAsync(identity.AccountId, cancellationToken);
            return Ok(feedback);
        }
        catch (IdentityUnauthorizedException)
        {
            return Unauthorized(new { error = "IDENTITY_UNAUTHORIZED", message = "The access token is missing, invalid, or expired." });
        }
        catch (IdentityUnavailableException)
        {
            return StatusCode(503, new { error = "IDENTITY_UNAVAILABLE", message = "Identity & Access Service is unavailable." });
        }
    }

    /// <summary>
    /// Retrieves public feedback and rating statistics for a service.
    /// </summary>
    [HttpGet("services")]
    [ProducesResponseType(typeof(ServiceFeedbackResponse), StatusCodes.Status200OK)]
    public async Task<IActionResult> GetServiceFeedback(
        [FromQuery] string? serviceName,
        [FromQuery] int page = 1,
        [FromQuery] int pageSize = 20,
        CancellationToken cancellationToken = default)
    {
        // Validate serviceName
        if (string.IsNullOrWhiteSpace(serviceName))
        {
            return BadRequest(new { error = "MISSING_SERVICE_NAME", message = "serviceName is required." });
        }

        serviceName = serviceName.Trim();

        // Validate page
        if (page < 1)
        {
            return BadRequest(new { error = "INVALID_PAGE", message = "page must be at least 1." });
        }

        // Validate pageSize
        if (pageSize < 1 || pageSize > 100)
        {
            return BadRequest(new { error = "INVALID_PAGE_SIZE", message = "pageSize must be between 1 and 100." });
        }

        var result = await _statisticsService.GetServiceFeedbackAsync(serviceName, page, pageSize, cancellationToken);
        return Ok(result);
    }

    private static bool IsUniqueConstraintViolation(DbUpdateException ex)
    {
        return ex.InnerException?.Message.Contains("UNIQUE constraint failed", StringComparison.OrdinalIgnoreCase) == true;
    }
}
