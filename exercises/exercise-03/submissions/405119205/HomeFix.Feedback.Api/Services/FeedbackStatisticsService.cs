namespace HomeFix.Feedback.Api.Services;

using HomeFix.Feedback.Api.Data;
using HomeFix.Feedback.Api.DTOs;
using HomeFix.Feedback.Api.Entities;
using HomeFix.Utilities;
using Microsoft.EntityFrameworkCore;

/// <summary>
/// Service for public feedback statistics using HomeFix.Utilities.
/// </summary>
public sealed class FeedbackStatisticsService
{
    private readonly FeedbackDbContext _dbContext;

    public FeedbackStatisticsService(FeedbackDbContext dbContext)
    {
        _dbContext = dbContext;
    }

    public async Task<ServiceFeedbackResponse> GetServiceFeedbackAsync(
        string serviceName,
        int page,
        int pageSize,
        CancellationToken cancellationToken = default)
    {
        // Calculate statistics from ALL matching records
        var allRatings = await _dbContext.Feedbacks
            .Where(f => f.ServiceNameSnapshot == serviceName)
            .Select(f => f.Rating)
            .ToListAsync(cancellationToken);

        var statistics = FeedbackStatisticsCalculator.Calculate(allRatings);

        // Pagination applies only to the feedback array
        var feedback = await _dbContext.Feedbacks
            .Where(f => f.ServiceNameSnapshot == serviceName)
            .OrderByDescending(f => f.CreatedAt)
            .ThenByDescending(f => f.Id)
            .Skip((page - 1) * pageSize)
            .Take(pageSize)
            .Select(f => new PublicFeedbackDto
            {
                Id = f.Id,
                Rating = f.Rating,
                Comment = f.Comment,
                CreatedAt = f.CreatedAt
            })
            .ToListAsync(cancellationToken);

        var totalPages = statistics.TotalReviews == 0
            ? 0
            : (int)Math.Ceiling((double)statistics.TotalReviews / pageSize);

        return new ServiceFeedbackResponse
        {
            ServiceName = serviceName,
            AverageRating = statistics.AverageRating,
            TotalReviews = statistics.TotalReviews,
            RatingDistribution = new RatingDistribution
            {
                OneStar = statistics.OneStar,
                TwoStars = statistics.TwoStars,
                ThreeStars = statistics.ThreeStars,
                FourStars = statistics.FourStars,
                FiveStars = statistics.FiveStars
            },
            Page = page,
            PageSize = pageSize,
            TotalPages = totalPages,
            Feedback = feedback
        };
    }

    public async Task<List<MyFeedbackDto>> GetMyFeedbackAsync(int customerId, CancellationToken cancellationToken = default)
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
