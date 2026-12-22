namespace HomeFix.Feedback.Api.Configuration;

/// <summary>
/// Configuration settings for the Feedback Service's database path.
/// </summary>
public sealed class FeedbackSettings
{
    /// <summary>
    /// Gets or sets the path to the Feedback SQLite database.
    /// Relative paths are resolved against the application content root.
    /// Environment variable override: Feedback__DatabasePath
    /// </summary>
    public string DatabasePath { get; set; } = "instance/feedback.db";
}
