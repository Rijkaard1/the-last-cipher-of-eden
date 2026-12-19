using Eden.Server.Api.Infrastructure;
using Eden.Server.Api.Services;

namespace Eden.Server.Api.Endpoints;

/// <summary>The calls of step S5: the shop, the leaderboards, the Daily Challenge and the achievements.</summary>
public static class OnlineEndpoints
{
    public static void MapOnline(this RouteGroupBuilder authed, RouteGroupBuilder open)
    {
        authed.MapGet("/shop", async (HttpContext c, ShopService shop) => Results.Ok(await shop.ListAsync(PlayerService.Current(c))));

        authed.MapPost("/shop/purchases", async (HttpContext c, ShopService shop) =>
        {
            var (body, created) = await shop.BuyAsync(PlayerService.Current(c), await RequestBody.ReadAsync<PurchaseRequest>(c));
            return Results.Json(body, statusCode: created ? StatusCodes.Status201Created : StatusCodes.Status200OK);   // the same purchase again: 200 and the same answer
        });

        authed.MapPut("/me/profile", async (HttpContext c, ShopService shop) =>
            Results.Ok(await shop.WearAsync(PlayerService.Current(c), (await RequestBody.ReadAsync<CostumeRequest>(c)).CostumeCode)));

        authed.MapGet("/me/achievements", async (HttpContext c, AchievementService achievements) => Results.Ok(await achievements.ListAsync(PlayerService.Current(c))));

        // a board can be read without a key (without the player's own position); with a key it holds the position too
        open.MapGet("/leaderboards/{mode}/{language}", async (string mode, string language, int? band, string? scope, HttpContext c, BoardService boards, PlayerService players) =>
            Results.Ok(await boards.GetAsync(await players.TryAuthenticateAsync(c), mode, language, band, scope)));

        authed.MapGet("/daily/{language}", async (string language, HttpContext c, DailyService daily) => Results.Ok(await daily.GetAsync(PlayerService.Current(c), language)));
        authed.MapGet("/daily/{language}/board", async (string language, string? date, HttpContext c, DailyService daily) =>
            Results.Ok(await daily.BoardAsync(PlayerService.Current(c), language, date)));
    }
}
