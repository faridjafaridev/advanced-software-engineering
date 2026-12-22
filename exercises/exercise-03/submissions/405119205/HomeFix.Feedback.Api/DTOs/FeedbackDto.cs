namespace HomeFix.Feedback.Api.DTOs;

/// <summary>
/// Response for created feedback.
/// </summary>
public sealed class FeedbackDto
{
    public int Id { get; set; }
    public string BookingCode { get; set; } = string.Empty;
    public int CustomerId { get; set; }
    public string ServiceNameSnapshot { get; set; } = string.Empty;
    public int Rating { get; set; }
    public string? Comment { get; set; }
    public DateTime CreatedAt { get; set; }
}
