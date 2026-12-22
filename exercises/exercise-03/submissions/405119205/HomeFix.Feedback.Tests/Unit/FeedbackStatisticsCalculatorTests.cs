using HomeFix.Utilities;

namespace HomeFix.Feedback.Tests.Unit;

public class FeedbackStatisticsCalculatorTests
{
    [Fact]
    public void Calculate_NullInput_ReturnsEmptyStatistics()
    {
        // Act
        var result = FeedbackStatisticsCalculator.Calculate(null);

        // Assert
        Assert.Equal(0, result.TotalReviews);
        Assert.Equal(0.0, result.AverageRating);
        Assert.Equal(0, result.OneStar);
        Assert.Equal(0, result.TwoStars);
        Assert.Equal(0, result.ThreeStars);
        Assert.Equal(0, result.FourStars);
        Assert.Equal(0, result.FiveStars);
    }

    [Fact]
    public void Calculate_EmptyCollection_ReturnsZeroStatistics()
    {
        // Arrange
        var ratings = Array.Empty<int>();

        // Act
        var result = FeedbackStatisticsCalculator.Calculate(ratings);

        // Assert
        Assert.Equal(0, result.TotalReviews);
        Assert.Equal(0.0, result.AverageRating);
        Assert.Equal(0, result.OneStar);
        Assert.Equal(0, result.TwoStars);
        Assert.Equal(0, result.ThreeStars);
        Assert.Equal(0, result.FourStars);
        Assert.Equal(0, result.FiveStars);
    }

    [Fact]
    public void Calculate_SingleRating_ReturnsThatRating()
    {
        // Arrange
        var ratings = new[] { 5 };

        // Act
        var result = FeedbackStatisticsCalculator.Calculate(ratings);

        // Assert
        Assert.Equal(1, result.TotalReviews);
        Assert.Equal(5.0, result.AverageRating);
        Assert.Equal(0, result.OneStar);
        Assert.Equal(0, result.TwoStars);
        Assert.Equal(0, result.ThreeStars);
        Assert.Equal(0, result.FourStars);
        Assert.Equal(1, result.FiveStars);
    }

    [Fact]
    public void Calculate_MultipleRatings_ReturnsCorrectAggregates()
    {
        // Arrange
        var ratings = new[] { 5, 5, 4, 4, 3, 5, 5 };

        // Act
        var result = FeedbackStatisticsCalculator.Calculate(ratings);

        // Assert
        Assert.Equal(7, result.TotalReviews);
        Assert.Equal(4.43, result.AverageRating);
        Assert.Equal(0, result.OneStar);
        Assert.Equal(0, result.TwoStars);
        Assert.Equal(1, result.ThreeStars);
        Assert.Equal(2, result.FourStars);
        Assert.Equal(4, result.FiveStars);
    }

    [Fact]
    public void Calculate_RoundingMidpoint_ReturnsRoundedAverage()
    {
        // Arrange
        var ratings = new[] { 4, 4, 4, 4, 4, 4, 4, 5 };

        // Act
        var result = FeedbackStatisticsCalculator.Calculate(ratings);

        // Assert
        Assert.Equal(8, result.TotalReviews);
        Assert.Equal(4.13, result.AverageRating);
    }

    [Fact]
    public void Calculate_RatingBelowOne_ThrowsArgumentOutOfRangeException()
    {
        // Arrange
        var ratings = new[] { 0 };

        // Act & Assert
        Assert.Throws<ArgumentOutOfRangeException>(() => FeedbackStatisticsCalculator.Calculate(ratings));
    }

    [Fact]
    public void Calculate_RatingAboveFive_ThrowsArgumentOutOfRangeException()
    {
        // Arrange
        var ratings = new[] { 6 };

        // Act & Assert
        Assert.Throws<ArgumentOutOfRangeException>(() => FeedbackStatisticsCalculator.Calculate(ratings));
    }

    [Fact]
    public void Calculate_StarDistributionSumsToTotalReviews()
    {
        // Arrange
        var ratings = new[] { 1, 2, 3, 4, 5, 5, 4, 3, 2, 1 };

        // Act
        var result = FeedbackStatisticsCalculator.Calculate(ratings);

        // Assert
        Assert.Equal(10, result.TotalReviews);
        Assert.Equal(
            result.OneStar + result.TwoStars + result.ThreeStars + result.FourStars + result.FiveStars,
            result.TotalReviews);
    }

    [Fact]
    public void Calculate_LargeInput_ReturnsCorrectStatistics()
    {
        // Arrange
        var ratings = Enumerable.Range(1, 10000).Select(i => ((i % 5) + 1)).ToArray();

        // Act
        var result = FeedbackStatisticsCalculator.Calculate(ratings);

        // Assert
        Assert.Equal(10000, result.TotalReviews);
        Assert.Equal(
            result.OneStar + result.TwoStars + result.ThreeStars + result.FourStars + result.FiveStars,
            result.TotalReviews);
    }

    [Fact]
    public void Calculate_SinglePassEnumerable_EnumeratedOnce()
    {
        // Arrange
        var counter = new EnumerationCounter();
        var enumerable = new CountingEnumerable(new[] { 3, 4, 5 }, counter);

        // Act
        var result = FeedbackStatisticsCalculator.Calculate(enumerable);

        // Assert
        Assert.Equal(3, result.TotalReviews);
        Assert.Equal(1, counter.Count);
    }

    private sealed class EnumerationCounter
    {
        public int Count { get; private set; }

        public void Increment() => Count++;
    }

    private sealed class CountingEnumerable : IEnumerable<int>
    {
        private readonly int[] _data;
        private readonly EnumerationCounter _counter;

        public CountingEnumerable(int[] data, EnumerationCounter counter)
        {
            _data = data;
            _counter = counter;
        }

        public IEnumerator<int> GetEnumerator()
        {
            _counter.Increment();
            return ((IEnumerable<int>)_data).GetEnumerator();
        }

        System.Collections.IEnumerator System.Collections.IEnumerable.GetEnumerator() => GetEnumerator();
    }
}
