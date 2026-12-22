using System.ComponentModel.DataAnnotations;
using System.Text.Json.Serialization;

namespace HomeFix.Feedback.Api.DTOs;

/// <summary>
/// Request for creating feedback.
/// </summary>
[JsonUnmappedMemberHandling(JsonUnmappedMemberHandling.Disallow)]
public sealed class CreateFeedbackRequest
{
    [JsonPropertyName("bookingCode")]
    [Required]
    public string BookingCode { get; set; } = string.Empty;

    [JsonPropertyName("rating")]
    [Required]
    [Range(1, 5)]
    public int Rating { get; set; }

    [JsonPropertyName("comment")]
    [StringLength(500)]
    public string? Comment { get; set; }
}
