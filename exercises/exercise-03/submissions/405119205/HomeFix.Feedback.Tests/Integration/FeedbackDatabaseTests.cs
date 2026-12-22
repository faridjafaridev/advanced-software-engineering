using HomeFix.Feedback.Api.Data;
using Entities = HomeFix.Feedback.Api.Entities;
using Microsoft.Data.Sqlite;
using Microsoft.EntityFrameworkCore;

namespace HomeFix.Feedback.Tests.Integration;

public class FeedbackDatabaseTests : IDisposable
{
    private readonly string _dbPath;

    public FeedbackDatabaseTests()
    {
        _dbPath = Path.Combine(Path.GetTempPath(), $"feedback_test_{Guid.NewGuid():N}.db");
    }

    public void Dispose()
    {
        try
        {
            File.Delete(_dbPath);
        }
        catch
        {
            // Ignore cleanup errors
        }
    }

    private FeedbackDbContext CreateContext(string? dbPath = null)
    {
        var path = dbPath ?? _dbPath;
        var connection = new SqliteConnection($"Data Source={path}");
        var options = new DbContextOptionsBuilder<FeedbackDbContext>()
            .UseSqlite(connection)
            .Options;
        return new FeedbackDbContext(options);
    }

    [Fact]
    public void ValidFeedback_CanBePersistedAndRetrieved()
    {
        // Arrange
        using var context = CreateContext();
        context.Database.EnsureCreated();

        var feedback = new Entities.Feedback
        {
            BookingCode = "HF-001",
            CustomerId = 1,
            ServiceNameSnapshot = "Plumbing Repair",
            Rating = 5,
            Comment = "Excellent service.",
            CreatedAt = DateTime.UtcNow
        };

        // Act
        context.Feedbacks.Add(feedback);
        context.SaveChanges();

        // Assert
        var retrieved = context.Feedbacks.First(f => f.BookingCode == "HF-001");
        Assert.Equal("HF-001", retrieved.BookingCode);
        Assert.Equal(1, retrieved.CustomerId);
        Assert.Equal("Plumbing Repair", retrieved.ServiceNameSnapshot);
        Assert.Equal(5, retrieved.Rating);
        Assert.Equal("Excellent service.", retrieved.Comment);
        Assert.Equal(DateTimeKind.Utc, retrieved.CreatedAt.Kind);
    }

    [Fact]
    public void DuplicateBookingCode_IsRejectedBySqlite()
    {
        // Arrange
        using var context = CreateContext();
        context.Database.EnsureCreated();

        context.Feedbacks.Add(new Entities.Feedback
        {
            BookingCode = "HF-DUP",
            CustomerId = 1,
            ServiceNameSnapshot = "Plumbing Repair",
            Rating = 4,
            Comment = null,
            CreatedAt = DateTime.UtcNow
        });
        context.SaveChanges();

        // Act & Assert
        var ex = Assert.Throws<DbUpdateException>(() =>
        {
            context.Feedbacks.Add(new Entities.Feedback
            {
                BookingCode = "HF-DUP",
                CustomerId = 2,
                ServiceNameSnapshot = "Electrical Repair",
                Rating = 3,
                Comment = null,
                CreatedAt = DateTime.UtcNow
            });
            context.SaveChanges();
        });
        Assert.NotNull(ex.InnerException);
    }

    [Fact]
    public void RatingZero_ViolatesDatabaseCheckConstraint()
    {
        // Arrange
        using var context = CreateContext();
        context.Database.EnsureCreated();

        // Act & Assert
        var ex = Assert.Throws<DbUpdateException>(() =>
        {
            context.Feedbacks.Add(new Entities.Feedback
            {
                BookingCode = "HF-R0",
                CustomerId = 1,
                ServiceNameSnapshot = "Plumbing Repair",
                Rating = 0,
                Comment = null,
                CreatedAt = DateTime.UtcNow
            });
            context.SaveChanges();
        });
        Assert.NotNull(ex.InnerException);
    }

    [Fact]
    public void RatingSix_ViolatesDatabaseCheckConstraint()
    {
        // Arrange
        using var context = CreateContext();
        context.Database.EnsureCreated();

        // Act & Assert
        var ex = Assert.Throws<DbUpdateException>(() =>
        {
            context.Feedbacks.Add(new Entities.Feedback
            {
                BookingCode = "HF-R6",
                CustomerId = 1,
                ServiceNameSnapshot = "Plumbing Repair",
                Rating = 6,
                Comment = null,
                CreatedAt = DateTime.UtcNow
            });
            context.SaveChanges();
        });
        Assert.NotNull(ex.InnerException);
    }

    [Fact]
    public void NullComment_IsAllowed()
    {
        // Arrange
        using var context = CreateContext();
        context.Database.EnsureCreated();

        var feedback = new Entities.Feedback
        {
            BookingCode = "HF-NC",
            CustomerId = 1,
            ServiceNameSnapshot = "Plumbing Repair",
            Rating = 3,
            Comment = null,
            CreatedAt = DateTime.UtcNow
        };

        // Act
        context.Feedbacks.Add(feedback);
        context.SaveChanges();

        // Assert
        var retrieved = context.Feedbacks.First(f => f.BookingCode == "HF-NC");
        Assert.Null(retrieved.Comment);
    }

    [Fact]
    public void CommentLength500_IsAccepted()
    {
        // Arrange
        using var context = CreateContext();
        context.Database.EnsureCreated();

        var feedback = new Entities.Feedback
        {
            BookingCode = "HF-C500",
            CustomerId = 1,
            ServiceNameSnapshot = "Plumbing Repair",
            Rating = 4,
            Comment = new string('A', 500),
            CreatedAt = DateTime.UtcNow
        };

        // Act
        context.Feedbacks.Add(feedback);
        context.SaveChanges();

        // Assert
        var retrieved = context.Feedbacks.First(f => f.BookingCode == "HF-C500");
        Assert.Equal(500, retrieved.Comment?.Length);
    }

    [Fact]
    public void CommentLength501_IsRejectedBySqlite()
    {
        // Arrange
        using var context = CreateContext();
        context.Database.EnsureCreated();

        // Act & Assert
        var ex = Assert.Throws<DbUpdateException>(() =>
        {
            context.Feedbacks.Add(new Entities.Feedback
            {
                BookingCode = "HF-C501",
                CustomerId = 1,
                ServiceNameSnapshot = "Plumbing Repair",
                Rating = 4,
                Comment = new string('A', 501),
                CreatedAt = DateTime.UtcNow
            });
            context.SaveChanges();
        });
        Assert.NotNull(ex.InnerException);
    }

    [Fact]
    public void MultipleDistinctBookings_CanBeStored()
    {
        // Arrange
        using var context = CreateContext();
        context.Database.EnsureCreated();

        context.Feedbacks.AddRange(
            new Entities.Feedback { BookingCode = "HF-M1", CustomerId = 1, ServiceNameSnapshot = "Svc1", Rating = 5, Comment = null, CreatedAt = DateTime.UtcNow },
            new Entities.Feedback { BookingCode = "HF-M2", CustomerId = 2, ServiceNameSnapshot = "Svc2", Rating = 3, Comment = null, CreatedAt = DateTime.UtcNow },
            new Entities.Feedback { BookingCode = "HF-M3", CustomerId = 1, ServiceNameSnapshot = "Svc1", Rating = 4, Comment = null, CreatedAt = DateTime.UtcNow }
        );
        context.SaveChanges();

        // Act
        var count = context.Feedbacks.Count();

        // Assert
        Assert.Equal(3, count);
    }

    [Fact]
    public void CreatedAt_IsStoredAsUtc()
    {
        // Arrange
        using var context = CreateContext();
        context.Database.EnsureCreated();

        var utcTime = new DateTime(2026, 12, 20, 10, 30, 0, DateTimeKind.Utc);
        var feedback = new Entities.Feedback
        {
            BookingCode = "HF-UTC",
            CustomerId = 1,
            ServiceNameSnapshot = "Plumbing Repair",
            Rating = 5,
            Comment = null,
            CreatedAt = utcTime
        };

        // Act
        context.Feedbacks.Add(feedback);
        context.SaveChanges();

        // Assert
        var retrieved = context.Feedbacks.First(f => f.BookingCode == "HF-UTC");
        Assert.Equal(DateTimeKind.Utc, retrieved.CreatedAt.Kind);
        Assert.Equal(utcTime, retrieved.CreatedAt);
    }

    [Fact]
    public void MigrationSchema_HasExpectedColumns()
    {
        // Arrange
        using var context = CreateContext();
        context.Database.EnsureCreated();

        // Act
        using var command = context.Database.GetDbConnection().CreateCommand();
        command.CommandText = "PRAGMA table_info('Feedback')";
        context.Database.OpenConnection();
        using var reader = command.ExecuteReader();

        // Assert
        var columns = new List<string>();
        while (reader.Read())
        {
            columns.Add(reader.GetString(1));
        }

        Assert.Contains("Id", columns);
        Assert.Contains("BookingCode", columns);
        Assert.Contains("CustomerId", columns);
        Assert.Contains("ServiceNameSnapshot", columns);
        Assert.Contains("Rating", columns);
        Assert.Contains("Comment", columns);
        Assert.Contains("CreatedAt", columns);
        Assert.DoesNotContain("ServiceId", columns);
    }

    [Fact]
    public void MigrationSchema_HasUniqueIndexOnBookingCode()
    {
        // Arrange
        using var context = CreateContext();
        context.Database.EnsureCreated();

        // Act
        using var command = context.Database.GetDbConnection().CreateCommand();
        command.CommandText = "PRAGMA index_list('Feedback')";
        context.Database.OpenConnection();
        using var reader = command.ExecuteReader();

        // Assert
        var indexes = new List<string>();
        while (reader.Read())
        {
            indexes.Add(reader.GetString(1));
        }

        Assert.Contains("IX_Feedback_BookingCode", indexes);
    }

    [Fact]
    public void MigrationSchema_HasRatingCheckConstraint()
    {
        // Arrange
        using var context = CreateContext();
        context.Database.EnsureCreated();

        // Act
        using var command = context.Database.GetDbConnection().CreateCommand();
        command.CommandText = "SELECT sql FROM sqlite_master WHERE type='table' AND name='Feedback'";
        context.Database.OpenConnection();
        var sql = (string?)command.ExecuteScalar() ?? string.Empty;

        // Assert
        Assert.Contains("Rating", sql);
        Assert.Contains("CHECK", sql);
    }

    [Fact]
    public void MigrationSchema_HasCommentLengthCheckConstraint()
    {
        // Arrange
        using var context = CreateContext();
        context.Database.EnsureCreated();

        // Act
        using var command = context.Database.GetDbConnection().CreateCommand();
        command.CommandText = "SELECT sql FROM sqlite_master WHERE type='table' AND name='Feedback'";
        context.Database.OpenConnection();
        var sql = (string?)command.ExecuteScalar() ?? string.Empty;

        // Assert
        Assert.Contains("Comment", sql);
        Assert.Contains("CHECK", sql);
    }

    [Fact]
    public void MigrationSchema_HasNoServiceIdColumn()
    {
        // Arrange
        using var context = CreateContext();
        context.Database.EnsureCreated();

        // Act
        using var command = context.Database.GetDbConnection().CreateCommand();
        command.CommandText = "PRAGMA table_info('Feedback')";
        context.Database.OpenConnection();
        using var reader = command.ExecuteReader();

        // Assert
        var columns = new List<string>();
        while (reader.Read())
        {
            columns.Add(reader.GetString(1));
        }

        Assert.DoesNotContain("ServiceId", columns);
    }
}
