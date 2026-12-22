namespace HomeFix.Feedback.Api.Entities;

/// <summary>
/// Represents a feedback record owned by the Feedback Service.
/// </summary>
public sealed class Feedback
{
    /// <summary>
    /// Gets or sets the primary key.
    /// </summary>
    public int Id { get; set; }

    /// <summary>
    /// Gets or sets the booking code this feedback is for. Unique constraint enforced by SQLite.
    /// </summary>
    public string BookingCode { get; set; } = string.Empty;

    /// <summary>
    /// Gets or sets the customer account ID (logical reference to Identity service, not a foreign key).
    /// Internal only — never exposed in public API responses.
    /// </summary>
    public int CustomerId { get; set; }

    /// <summary>
    /// Gets or sets the service name snapshot from the verified Booking Management response.
    /// </summary>
    public string ServiceNameSnapshot { get; set; } = string.Empty;

    /// <summary>
    /// Gets or sets the rating (1-5). CHECK constraint enforced by SQLite.
    /// </summary>
    public int Rating { get; set; }

    /// <summary>
    /// Gets or sets the optional comment, trimmed and limited to 500 characters.
    /// </summary>
    public string? Comment { get; set; }

    /// <summary>
    /// Gets or sets the UTC timestamp when the feedback was created.
    /// </summary>
    public DateTime CreatedAt { get; set; }
}
