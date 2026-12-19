using Eden.Server.Api.Infrastructure;
using Eden.Server.Api.Services;

namespace Eden.Server.Api.Endpoints;

/// <summary>The calls of a player that has a key: runs, sync, history, statistics, inventory and saves (step S4).</summary>
public static class RunEndpoints
{
    public static void MapRuns(this RouteGroupBuilder authed)
    {
        authed.MapPost("/runs", async (HttpContext c, RunService runs) =>
        {
            var body = await RequestBody.ReadAsync<RunSubmission>(c);
            var (result, created) = await runs.SubmitAsync(PlayerService.Current(c), body);
            return Results.Json(result, statusCode: created ? StatusCodes.Status201Created : StatusCodes.Status200OK);   // a run that is sent again gets 200 and the same answer
        }).RequireRateLimiting("runs");

        authed.MapGet("/runs/{id:guid}", async (Guid id, HttpContext c, RunService runs) => Results.Ok(await runs.GetAsync(PlayerService.Current(c), id)));

        authed.MapPost("/sync", async (HttpContext c, SyncService sync) =>
            Results.Ok(await sync.RunAsync(PlayerService.Current(c), await RequestBody.ReadAsync<SyncRequest>(c)))).RequireRateLimiting("runs");

        authed.MapGet("/me/history", async (HttpContext c, string? cursor, ProfileService profile) => Results.Ok(await profile.HistoryAsync(PlayerService.Current(c), cursor)));
        authed.MapGet("/me/stats", async (HttpContext c, string? language, ProfileService profile) => Results.Ok(await profile.StatsAsync(PlayerService.Current(c), language)));
        authed.MapGet("/me/inventory", async (HttpContext c, ProfileService profile) => Results.Ok(await profile.InventoryAsync(PlayerService.Current(c))));

        authed.MapGet("/me/saves", async (HttpContext c, ProfileService profile) => Results.Ok(await profile.SavesAsync(PlayerService.Current(c))));
        authed.MapGet("/me/saves/{language}", async (string language, HttpContext c, ProfileService profile) => Results.Ok(await profile.GetSaveAsync(PlayerService.Current(c), language)));
        authed.MapPut("/me/saves/{language}", async (string language, HttpContext c, ProfileService profile) =>
        {
            var (save, stored) = await profile.PutSaveAsync(PlayerService.Current(c), language, await RequestBody.ReadAsync<SavePayload>(c));
            return Results.Json(save, statusCode: stored ? StatusCodes.Status200OK : StatusCodes.Status409Conflict);   // 409: the save of the server is newer and is in the answer
        });
    }
}
