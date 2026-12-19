using Eden.Server.Api.Infrastructure;
using Eden.Server.Api.Services;

namespace Eden.Server.Api.Endpoints;

public static class PlayerEndpoints
{
    public sealed record ProfileStart(string? Name);
    public sealed record NameBody(string? Name);
    public sealed record CodeBody(string? Code);
    public sealed record AccountBody(string? Username, string? Password);
    public sealed record LoginBody(string? Username, string? Password, bool ReplaceLocal);
    public sealed record PasswordBody(string? CurrentPassword, string? NewPassword);
    public sealed record DeleteBody(string? Password);

    /// <param name="secured">Calls that need the version of the game.</param>
    public static void MapPlayers(this RouteGroupBuilder secured)
    {
        // the two calls that accept a key the server has not seen yet (the key itself is read from the header)
        secured.MapPost("/me", async (HttpContext c, PlayerService players) =>
        {
            var body = await RequestBody.ReadAsync<ProfileStart>(c);
            var (me, created) = await players.IntroduceAsync(c, body.Name);
            return created ? Results.Created("/api/v1/me", me) : Results.Ok(me);
        }).RequireRateLimiting("profile-create");

        secured.MapPost("/auth/login", async (HttpContext c, PlayerService players) =>
        {
            var body = await RequestBody.ReadAsync<LoginBody>(c);
            return Results.Ok(await players.LoginAsync(c, body.Username, body.Password, body.ReplaceLocal));
        }).RequireRateLimiting("login");

        // every other call needs a player that the server knows
        var authed = secured.MapGroup("").AddEndpointFilter<PlayerAuthFilter>();

        authed.MapGet("/me", async (HttpContext c, PlayerService players) => Results.Ok(await players.ToMeAsync(PlayerService.Current(c))));

        authed.MapDelete("/me", async (HttpContext c, PlayerService players) =>
        {
            var body = await RequestBody.ReadOptionalAsync<DeleteBody>(c);
            await players.DeleteAsync(c, body?.Password);
            return Results.NoContent();
        });

        authed.MapPut("/me/name", async (HttpContext c, PlayerService players) =>
        {
            var body = await RequestBody.ReadAsync<NameBody>(c);
            return Results.Ok(await players.RenameAsync(PlayerService.Current(c).Id, body.Name));
        });

        authed.MapPost("/me/teacher", async (HttpContext c, PlayerService players) =>
        {
            var body = await RequestBody.ReadAsync<CodeBody>(c);
            return Results.Ok(await players.BecomeTeacherAsync(PlayerService.Current(c).Id, body.Code));
        });

        authed.MapPost("/me/account", async (HttpContext c, PlayerService players) =>
        {
            var body = await RequestBody.ReadAsync<AccountBody>(c);
            return Results.Ok(await players.AddAccountAsync(PlayerService.Current(c), body.Username, body.Password));
        }).RequireRateLimiting("account-create");

        authed.MapPut("/me/password", async (HttpContext c, PlayerService players) =>
        {
            var body = await RequestBody.ReadAsync<PasswordBody>(c);
            await players.ChangePasswordAsync(c, body.CurrentPassword, body.NewPassword);
            return Results.NoContent();
        });

        authed.MapPost("/auth/logout", async (HttpContext c, PlayerService players) =>
        {
            await players.LogoutAsync(c);
            return Results.NoContent();
        });

        authed.MapRuns();
        authed.MapOnline(secured);
        authed.MapSocial();

        // administrator
        authed.MapGroup("/admin").AddEndpointFilter<AdminFilter>().MapAdmin();
    }
}
