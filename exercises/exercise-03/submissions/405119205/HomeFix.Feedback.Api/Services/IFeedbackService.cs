namespace HomeFix.Feedback.Api.Services;

using HomeFix.Feedback.Api.Clients;
using HomeFix.Feedback.Api.DTOs;

/// <summary>
/// Service for feedback business logic.
/// </summary>
public interface IFeedbackService
{
    Task<FeedbackDto> CreateFeedbackAsync(
        string token,
        CreateFeedbackRequest request,
        CancellationToken cancellationToken = default);

    Task<IdentityVerifyResponse> VerifyIdentityAsync(
        string token,
        CancellationToken cancellationToken = default);

    Task<List<MyFeedbackDto>> GetMyFeedbackAsync(
        int customerId,
        CancellationToken cancellationToken = default);
}
