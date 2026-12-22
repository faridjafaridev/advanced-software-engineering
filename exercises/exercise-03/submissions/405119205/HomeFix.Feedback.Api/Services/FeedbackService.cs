namespace HomeFix.Feedback.Api.Services;

using HomeFix.Feedback.Api.Clients;
using HomeFix.Feedback.Api.Data;
using HomeFix.Feedback.Api.DTOs;
using HomeFix.Feedback.Api.Entities;
using Microsoft.EntityFrameworkCore;

/// <summary>
/// Feedback business service.
/// </summary>
public sealed class FeedbackService : IFeedbackService
{
    private readonly FeedbackDbContext _dbContext;
    private readonly IIdentityClient _identityClient;
    private readonly IBookingClient _bookingClient;

    public FeedbackService(
        FeedbackDbContext dbContext,
        IIdentityClient identityClient,
        IBookingClient bookingClient)
    {
        _dbContext = dbContext;
        _identityClient = identityClient;
        _bookingClient = bookingClient;
    }

    public async Task<FeedbackDto> CreateFeedbackAsync(
        string token,
        CreateFeedbackRequest request,
        CancellationToken cancellationToken = default)
    {
        // Step 1: Verify identity
        var identity = await _identityClient.VerifyTokenAsync(token, cancellationToken);

        // Step 2: Require CUSTOMER role
        if (!string.Equals(identity.Role, "CUSTOMER", StringComparison.OrdinalIgnoreCase))
        {
            throw new ForbiddenFeedbackException("Only customers can submit feedback.");
        }

        // Step 3: Verify booking (Python enforces ownership)
        var booking = await _bookingClient.GetBookingAsync(request.BookingCode.Trim(), token, cancellationToken);

        // Step 4: Require COMPLETED status
        if (!string.Equals(booking.Status, "COMPLETED", StringComparison.OrdinalIgnoreCase))
        {
            throw new BookingNotCompletedException("Feedback is only allowed for completed bookings.");
        }

        // Step 5: Check for duplicate
        var existing = await _dbContext.Feedbacks
            .FirstOrDefaultAsync(f => f.BookingCode == request.BookingCode.Trim(), cancellationToken);
        if (existing != null)
        {
            throw new DuplicateFeedbackException("Feedback already exists for this booking.");
        }

        // Step 6: Persist
        var feedback = new Feedback
        {
            BookingCode = request.BookingCode.Trim(),
            CustomerId = identity.AccountId,
            ServiceNameSnapshot = booking.ServiceName,
            Rating = request.Rating,
            Comment = request.Comment?.Trim(),
            CreatedAt = DateTime.UtcNow
        };

        _dbContext.Feedbacks.Add(feedback);
        await _dbContext.SaveChangesAsync(cancellationToken);

        return new FeedbackDto
        {
            Id = feedback.Id,
            BookingCode = feedback.BookingCode,
            CustomerId = feedback.CustomerId,
            ServiceNameSnapshot = feedback.ServiceNameSnapshot,
            Rating = feedback.Rating,
            Comment = feedback.Comment,
            CreatedAt = feedback.CreatedAt
        };
    }

    public async Task<IdentityVerifyResponse> VerifyIdentityAsync(
        string token,
        CancellationToken cancellationToken = default)
    {
        return await _identityClient.VerifyTokenAsync(token, cancellationToken);
    }

    public async Task<List<MyFeedbackDto>> GetMyFeedbackAsync(
        int customerId,
        CancellationToken cancellationToken = default)
    {
        return await _dbContext.Feedbacks
            .Where(f => f.CustomerId == customerId)
            .OrderByDescending(f => f.CreatedAt)
            .ThenByDescending(f => f.Id)
            .Select(f => new MyFeedbackDto
            {
                Id = f.Id,
                CustomerId = f.CustomerId,
                ServiceNameSnapshot = f.ServiceNameSnapshot,
                Rating = f.Rating,
                Comment = f.Comment,
                CreatedAt = f.CreatedAt
            })
            .ToListAsync(cancellationToken);
    }
}

/// <summary>
/// Exception for forbidden feedback submissions.
/// </summary>
public sealed class ForbiddenFeedbackException : Exception
{
    public ForbiddenFeedbackException(string message) : base(message) { }
}

/// <summary>
/// Exception for booking not completed.
/// </summary>
public sealed class BookingNotCompletedException : Exception
{
    public BookingNotCompletedException(string message) : base(message) { }
}

/// <summary>
/// Exception for duplicate feedback.
/// </summary>
public sealed class DuplicateFeedbackException : Exception
{
    public DuplicateFeedbackException(string message) : base(message) { }
}
