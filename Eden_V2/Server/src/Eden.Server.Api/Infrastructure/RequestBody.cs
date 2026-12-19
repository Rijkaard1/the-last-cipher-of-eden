using System.Text.Json;
using Eden.Server.Domain;
using Microsoft.AspNetCore.Http.Json;
using Microsoft.Extensions.Options;

namespace Eden.Server.Api.Infrastructure;

public static class RequestBody
{
    /// <summary>Reads the JSON body. A missing or unreadable body is the error 422 validation_failed (nothing is stored).</summary>
    public static async Task<T> ReadAsync<T>(HttpContext context) where T : class
    {
        var body = await ReadOptionalAsync<T>(context);
        return body ?? throw ApiException.Validation("The request was refused.", new Dictionary<string, string> { ["body"] = "A JSON body is required." });
    }

    public static async Task<T?> ReadOptionalAsync<T>(HttpContext context) where T : class
    {
        // the body is at most 256 KB (BodyLimitMiddleware), so it is read whole; an empty body is "no body"
        using var buffer = new MemoryStream();
        await context.Request.Body.CopyToAsync(buffer, context.RequestAborted);
        if (buffer.Length == 0) return null;
        // a null character (as a byte or as the escape \u0000) cannot be stored in text by PostgreSQL, and no field of the game needs one
        if (buffer.GetBuffer().AsSpan(0, (int)buffer.Length).IndexOf((byte)0) >= 0 || System.Text.Encoding.UTF8.GetString(buffer.GetBuffer(), 0, (int)buffer.Length).Contains("\\u0000", StringComparison.OrdinalIgnoreCase))
            throw ApiException.Validation("The request was refused.", new Dictionary<string, string> { ["body"] = "The body has a character that is not allowed." });
        buffer.Position = 0;
        var options = context.RequestServices.GetRequiredService<IOptions<JsonOptions>>().Value.SerializerOptions;
        try { return await JsonSerializer.DeserializeAsync<T>(buffer, options, context.RequestAborted); }
        catch (JsonException)
        {
            throw ApiException.Validation("The request was refused.", new Dictionary<string, string> { ["body"] = "The body is not valid JSON." });
        }
    }

    public static string ClientAddress(HttpContext context) => context.Connection.RemoteIpAddress?.ToString() ?? "unknown";
}
