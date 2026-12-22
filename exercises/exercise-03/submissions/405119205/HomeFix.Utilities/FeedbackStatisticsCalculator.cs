namespace HomeFix.Utilities;

/// <summary>
/// Provides pure, reusable calculations for feedback rating statistics.
/// </summary>
public static class FeedbackStatisticsCalculator
{
    /// <summary>
    /// Calculates rating statistics from a collection of integer ratings.
    /// </summary>
    /// <param name="ratings">The ratings to aggregate, or null/empty for zero statistics.</param>
    /// <returns>A <see cref="FeedbackStatistics"/> instance with the computed aggregates.</returns>
    /// <exception cref="ArgumentOutOfRangeException">Thrown when any rating is outside the range 1-5.</exception>
    public static FeedbackStatistics Calculate(IEnumerable<int>? ratings)
    {
        if (ratings == null)
        {
            return new FeedbackStatistics
            {
                TotalReviews = 0,
                AverageRating = 0.0,
                OneStar = 0,
                TwoStars = 0,
                ThreeStars = 0,
                FourStars = 0,
                FiveStars = 0
            };
        }

        long sum = 0;
        int count = 0;
        int oneStar = 0;
        int twoStars = 0;
        int threeStars = 0;
        int fourStars = 0;
        int fiveStars = 0;

        foreach (int rating in ratings)
        {
            if (rating < 1 || rating > 5)
            {
                throw new ArgumentOutOfRangeException(
                    nameof(ratings),
                    rating,
                    "Rating must be an integer between 1 and 5.");
            }

            sum += rating;
            count++;

            switch (rating)
            {
                case 1:
                    oneStar++;
                    break;
                case 2:
                    twoStars++;
                    break;
                case 3:
                    threeStars++;
                    break;
                case 4:
                    fourStars++;
                    break;
                case 5:
                    fiveStars++;
                    break;
            }
        }

        double average = count == 0 ? 0.0 : Math.Round((double)sum / count, 2, MidpointRounding.AwayFromZero);

        return new FeedbackStatistics
        {
            TotalReviews = count,
            AverageRating = average,
            OneStar = oneStar,
            TwoStars = twoStars,
            ThreeStars = threeStars,
            FourStars = fourStars,
            FiveStars = fiveStars
        };
    }
}
