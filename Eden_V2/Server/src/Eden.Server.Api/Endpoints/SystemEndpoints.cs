using Eden.Server.Api.Infrastructure;
using Eden.Server.Data;
using Eden.Server.Domain;
using Microsoft.Extensions.Caching.Memory;
using Microsoft.Extensions.Options;

namespace Eden.Server.Api.Endpoints;

/// <summary>The System group of openapi.yaml: no player key is needed. (The content call comes with step S3.)</summary>
public static class SystemEndpoints
{
    public sealed record StatusBody(DateTimeOffset ServerTime, string MinClientVersion, int ContentVersion, DateOnly DailyDate, IReadOnlyList<string> ReleasedLanguages);

    public static void MapSystem(this RouteGroupBuilder api)
    {
        // Does not touch the database: it answers as soon as the web server runs, so a sleeping Render service can be woken.
        api.MapGet("/health", () => Results.Ok(new { status = "ok" }));

        api.MapGet("/health/db", async (DatabaseGate gate, CancellationToken ct) =>
        {
            using var limit = CancellationTokenSource.CreateLinkedTokenSource(ct);
            limit.CancelAfter(TimeSpan.FromSeconds(5));
            var ok = await new SystemRepository(gate.Require()).PingAsync(limit.Token);
            return ok ? Results.Ok(new { status = "ok" }) : throw ApiException.Unavailable("The database answered with a wrong value.");
        });

        api.MapGet("/status", async (DatabaseGate gate, IMemoryCache cache, IOptions<GameOptions> game, TimeProvider clock, CancellationToken ct) =>
        {
            // the content version and the released languages change only with a release, so 30 seconds of memory is enough
            var content = await cache.GetOrCreateAsync("content-info", async entry =>
            {
                entry.AbsoluteExpirationRelativeToNow = TimeSpan.FromSeconds(30);
                return await new SystemRepository(gate.Require()).GetContentInfoAsync(ct);
            });
            return Results.Ok(new StatusBody(BangkokTime.Now(clock), game.Value.MinClientVersion, content!.ContentVersion,
                BangkokTime.Today(clock), content.ReleasedLanguages));
        });
    }
}
