using Microsoft.AspNetCore.OpenApi;
using Microsoft.OpenApi;

namespace HomeFix.Feedback.Api.OpenApi;

/// <summary>
/// Documents Bearer JWT authentication for the protected Feedback endpoints
/// in the generated OpenAPI document, without changing runtime behaviour.
///
/// Applied to:
///   POST /api/feedback   - requires Bearer JWT
///   GET  /api/feedback/my - requires Bearer JWT
///
/// Not applied to:
///   GET  /api/feedback/services - public, no authentication required
/// </summary>
public sealed class FeedbackOpenApiTransformer : IOpenApiDocumentTransformer
{
    public Task TransformAsync(
        OpenApiDocument document,
        OpenApiDocumentTransformerContext context,
        CancellationToken cancellationToken)
    {
        document.Components ??= new OpenApiComponents();
        document.Components.SecuritySchemes ??= new Dictionary<string, IOpenApiSecurityScheme>();

        // Register the Bearer security scheme once.
        if (!document.Components.SecuritySchemes.ContainsKey("BearerAuth"))
        {
            document.Components.SecuritySchemes.Add(
                "BearerAuth",
                new OpenApiSecurityScheme
                {
                    Type = SecuritySchemeType.Http,
                    Scheme = "bearer",
                    BearerFormat = "JWT",
                    Description = "JWT Bearer access token obtained from the Identity & Access service."
                });
        }

        var bearerRef = new OpenApiSecuritySchemeReference("BearerAuth", document);

        foreach (var pathItem in document.Paths)
        {
            foreach (var operation in pathItem.Value.Operations)
            {
                bool requiresAuth =
                    (pathItem.Key == "/api/feedback" && operation.Key == HttpMethod.Post) ||
                    (pathItem.Key == "/api/feedback/my" && operation.Key == HttpMethod.Get);

                if (requiresAuth && operation.Value.Security == null)
                {
                    operation.Value.Security =
                    [
                        new OpenApiSecurityRequirement
                        {
                            [bearerRef] = []
                        }
                    ];
                }
            }
        }

        return Task.CompletedTask;
    }
}
