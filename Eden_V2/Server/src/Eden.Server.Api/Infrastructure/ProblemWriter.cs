using System.Text.Json;
using Eden.Server.Domain;

namespace Eden.Server.Api.Infrastructure;

public static class ProblemWriter
{
    public static async Task WriteAsync(HttpContext context, ApiProblem problem)
    {
        if (context.Response.HasStarted) return;
        context.Response.Clear();
        context.Response.StatusCode = problem.Status;
        context.Response.ContentType = "application/problem+json";
        if (problem.RetryAfterSeconds is { } seconds) context.Response.Headers.RetryAfter = seconds.ToString();
        var options = context.RequestServices.GetRequiredService<Microsoft.Extensions.Options.IOptions<Microsoft.AspNetCore.Http.Json.JsonOptions>>().Value.SerializerOptions;
        await JsonSerializer.SerializeAsync(context.Response.Body, problem, options);
    }

    public static ApiProblem ForStatus(int status) => status switch
    {
        404 => new(404, ErrorCodes.NotFound, "The thing was not found."),
        405 => new(405, ErrorCodes.MethodNotAllowed, "This method is not allowed here."),
        _ => new(status, "http_" + status, "The request was refused."),
    };
}
