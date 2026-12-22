namespace HomeFix.Feedback.Api.Data;

using HomeFix.Feedback.Api.Configuration;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;

/// <summary>
/// Provides extension methods for registering the Feedback database.
/// </summary>
public static class FeedbackDatabaseExtensions
{
    /// <summary>
    /// Adds the FeedbackDbContext to the service collection using SQLite.
    /// </summary>
    /// <param name="services">The service collection.</param>
    /// <param name="configuration">The application configuration.</param>
    /// <param name="contentRootPath">The application content root path.</param>
    /// <returns>The service collection for chaining.</returns>
    public static IServiceCollection AddFeedbackDatabase(
        this IServiceCollection services,
        IConfiguration configuration,
        string contentRootPath)
    {
        var feedbackSettings = configuration.GetSection("Feedback").Get<FeedbackSettings>()
            ?? new FeedbackSettings();

        var databasePath = ResolveDatabasePath(feedbackSettings.DatabasePath, contentRootPath);

        // Ensure parent directory exists
        var parentDirectory = Path.GetDirectoryName(databasePath);
        if (!string.IsNullOrEmpty(parentDirectory) && !Directory.Exists(parentDirectory))
        {
            Directory.CreateDirectory(parentDirectory);
        }

        var connectionString = $"Data Source={databasePath}";

        services.AddDbContext<FeedbackDbContext>(options =>
        {
            options.UseSqlite(connectionString);
        });

        return services;
    }

    private static string ResolveDatabasePath(string configuredPath, string contentRootPath)
    {
        // Support absolute paths as-is
        if (Path.IsPathRooted(configuredPath))
        {
            return configuredPath;
        }

        // Resolve relative paths against content root
        return Path.GetFullPath(Path.Combine(contentRootPath, configuredPath));
    }
}
