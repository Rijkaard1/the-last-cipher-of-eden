using Eden.Server.Domain;
using Npgsql;

namespace Eden.Server.Api.Infrastructure;

/// <summary>Gives every request an id (header X-Request-Id), which is also in every log line of the request.</summary>
public sealed class RequestIdMiddleware(RequestDelegate next, ILogger<RequestIdMiddleware> log)
{
    public const string Header = "X-Request-Id";

    public async Task Invoke(HttpContext context)
    {
        var id = Guid.NewGuid().ToString("N")[..16];
        context.Items[Header] = id;
        context.Response.OnStarting(() => { context.Response.Headers[Header] = id; return Task.CompletedTask; });
        using (log.BeginScope(new Dictionary<string, object> { ["RequestId"] = id }))
            await next(context);
    }
}

/// <summary>Turns a failure into the one error body. An unexpected failure shows nothing of its cause to the caller.</summary>
public sealed class ErrorMiddleware(RequestDelegate next, ILogger<ErrorMiddleware> log)
{
    public async Task Invoke(HttpContext context)
    {
        try
        {
            await next(context);
        }
        catch (ApiException e)
        {
            await ProblemWriter.WriteAsync(context, e.Problem);
        }
        catch (PostgresException e) when (e.SqlState is { Length: 5 } state && state.StartsWith("22", StringComparison.Ordinal))
        {
            // class 22 of PostgreSQL is "data exception": text that the database cannot store (a null character, a number that is too big). It is the caller's fault, not a failure of the database
            log.LogInformation("The database refused a value ({SqlState})", e.SqlState);
            await ProblemWriter.WriteAsync(context, new ApiProblem(422, ErrorCodes.ValidationFailed, "The request was refused.",
                Fields: new Dictionary<string, string> { ["body"] = "A value cannot be stored." }));
        }
        catch (Exception e) when (e is NpgsqlException or TimeoutException or System.Net.Sockets.SocketException)
        {
            log.LogWarning("The database is not reachable: {Message}", e.Message);
            await ProblemWriter.WriteAsync(context, ApiException.Unavailable("The database did not answer.").Problem);
        }
        catch (BadHttpRequestException)
        {
            await ProblemWriter.WriteAsync(context, new ApiProblem(422, ErrorCodes.ValidationFailed, "The request was refused.",
                Fields: new Dictionary<string, string> { ["body"] = "The request could not be read." }));
        }
        catch (OperationCanceledException) when (context.RequestAborted.IsCancellationRequested)
        {
            // the caller left; nothing to answer
        }
        catch (Exception e)
        {
            log.LogError(e, "Unexpected failure");
            await ProblemWriter.WriteAsync(context, new ApiProblem(500, ErrorCodes.ServerError, "The server failed."));
        }
    }
}

/// <summary>A body of more than 256 KB is refused before it is read (413). A run of 400 answers is about 60 KB.</summary>
public sealed class BodyLimitMiddleware(RequestDelegate next)
{
    public const long MaxBytes = 256 * 1024;

    public async Task Invoke(HttpContext context)
    {
        if (context.Request.ContentLength > MaxBytes)
        {
            await ProblemWriter.WriteAsync(context, new ApiProblem(413, ErrorCodes.PayloadTooLarge, "The request is too large."));
            return;
        }
        var feature = context.Features.Get<Microsoft.AspNetCore.Http.Features.IHttpMaxRequestBodySizeFeature>();   // not there in the test server
        if (feature is { IsReadOnly: false }) feature.MaxRequestBodySize = MaxBytes;
        await next(context);
    }
}

/// <summary>
/// For every call that is not a System call: the game sends X-Client-Version, and a version below the minimum gets 426.
/// The game then asks the player to update and keeps playing offline.
/// </summary>
public sealed class ClientVersionFilter(Microsoft.Extensions.Options.IOptions<GameOptions> options) : IEndpointFilter
{
    public async ValueTask<object?> InvokeAsync(EndpointFilterInvocationContext context, EndpointFilterDelegate next)
    {
        var minimum = ClientVersion.TryParse(options.Value.MinClientVersion, out var min) ? min : new ClientVersion(0, 0, 0);
        var header = context.HttpContext.Request.Headers["X-Client-Version"].ToString();
        if (!ClientVersion.TryParse(header, out var actual) || actual.CompareTo(minimum) < 0)
        {
            await ProblemWriter.WriteAsync(context.HttpContext, new ApiProblem(426, ErrorCodes.ClientTooOld,
                "The game must be updated.", $"The oldest accepted version is {minimum}."));
            return Results.Empty;
        }
        return await next(context);
    }
}
