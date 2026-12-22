namespace HomeFix.Feedback.Api.DTOs;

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
