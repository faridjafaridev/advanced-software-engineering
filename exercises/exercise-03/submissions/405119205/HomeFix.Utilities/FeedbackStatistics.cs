namespace HomeFix.Utilities;

/// <summary>
/// Represents aggregated rating statistics for feedback.
/// </summary>
public sealed class FeedbackStatistics
{
    /// <summary>
    /// Gets the total number of reviews.
    /// </summary>
    public int TotalReviews { get; init; }

    /// <summary>
    /// Gets the average rating, rounded to two decimal places.
    /// </summary>
    public double AverageRating { get; init; }

    /// <summary>
    /// Gets the count of 1-star ratings.
    /// </summary>
    public int OneStar { get; init; }

    /// <summary>
    /// Gets the count of 2-star ratings.
    /// </summary>
    public int TwoStars { get; init; }

    /// <summary>
    /// Gets the count of 3-star ratings.
    /// </summary>
    public int ThreeStars { get; init; }

    /// <summary>
    /// Gets the count of 4-star ratings.
    /// </summary>
    public int FourStars { get; init; }

    /// <summary>
    /// Gets the count of 5-star ratings.
    /// </summary>
    public int FiveStars { get; init; }
}
