namespace HomeFix.Feedback.Api.Data;

using HomeFix.Feedback.Api.Entities;
using Microsoft.EntityFrameworkCore;

/// <summary>
/// Database context for the Feedback Service's independent SQLite database.
/// </summary>
public sealed class FeedbackDbContext : DbContext
{
    /// <summary>
    /// Initializes a new instance of the <see cref="FeedbackDbContext"/> class.
    /// </summary>
    /// <param name="options">The DbContext options.</param>
    public FeedbackDbContext(DbContextOptions<FeedbackDbContext> options)
        : base(options)
    {
    }

    /// <summary>
    /// Gets or sets the feedback records.
    /// </summary>
    public DbSet<Feedback> Feedbacks { get; set; }

    /// <summary>
    /// Configures the entity schema and database constraints.
    /// </summary>
    /// <param name="modelBuilder">The model builder.</param>
    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        base.OnModelCreating(modelBuilder);

        modelBuilder.Entity<Feedback>(entity =>
        {
            entity.ToTable("Feedback");

            // Primary key
            entity.HasKey(f => f.Id);

            // Required properties
            entity.Property(f => f.BookingCode).IsRequired();
            entity.Property(f => f.CustomerId).IsRequired();
            entity.Property(f => f.ServiceNameSnapshot).IsRequired();
            entity.Property(f => f.Rating).IsRequired();
            entity.Property(f => f.CreatedAt).IsRequired();
            entity.Property(f => f.CreatedAt)
                .HasConversion(
                    v => v,
                    v => DateTime.SpecifyKind(v, DateTimeKind.Utc));

            // Optional property with max length in EF metadata
            entity.Property(f => f.Comment).HasMaxLength(500);

            // Unique index on BookingCode (enforced by SQLite)
            entity.HasIndex(f => f.BookingCode).IsUnique();

            // CHECK constraint on Rating (1-5) enforced by SQLite
            entity.ToTable(t => t.HasCheckConstraint(
                "CK_Feedback_Rating_1_5",
                "Rating >= 1 AND Rating <= 5"));

            // CHECK constraint on Comment length enforced by SQLite
            // SQLite does not enforce HasMaxLength at database level, so a CHECK constraint is required.
            entity.ToTable(t => t.HasCheckConstraint(
                "CK_Feedback_Comment_MaxLength_500",
                "Comment IS NULL OR length(Comment) <= 500"));
        });
    }
}
