using Eden.Server.Api.Infrastructure;
using Eden.Server.Api.Services;
using Eden.Server.Domain;

namespace Eden.Server.Api.Endpoints;

/// <summary>The calls of step S6: friends, Duels, classes and administration.</summary>
public static class SocialEndpoints
{
    public static void MapSocial(this RouteGroupBuilder authed)
    {
        // ---- friends
        authed.MapGet("/friends", async (HttpContext c, FriendService friends) => Results.Ok(await friends.ListAsync(PlayerService.Current(c))));
        authed.MapPost("/friends", async (HttpContext c, FriendService friends) =>
        {
            await friends.SendAsync(PlayerService.Current(c), (await RequestBody.ReadAsync<FriendRequest>(c)).FriendCode);
            return Results.StatusCode(StatusCodes.Status201Created);
        }).RequireRateLimiting("friend-requests");
        authed.MapPost("/friends/{friendCode}/accept", async (string friendCode, HttpContext c, FriendService friends) =>
        {
            await friends.AcceptAsync(PlayerService.Current(c), friendCode);
            return Results.NoContent();
        });
        authed.MapDelete("/friends/{friendCode}", async (string friendCode, HttpContext c, FriendService friends) =>
        {
            await friends.RemoveAsync(PlayerService.Current(c), friendCode);
            return Results.NoContent();
        });
        authed.MapPost("/friends/{friendCode}/block", async (string friendCode, HttpContext c, FriendService friends) =>
        {
            await friends.BlockAsync(PlayerService.Current(c), friendCode);
            return Results.NoContent();
        });

        // ---- Duels (the result of a Duel is a run: POST /runs with mode duel and the duelId)
        authed.MapGet("/duels", async (string? box, HttpContext c, DuelService duels) => Results.Ok(await duels.ListAsync(PlayerService.Current(c), box)));
        authed.MapPost("/duels", async (HttpContext c, DuelService duels) =>
        {
            var duel = await duels.CreateAsync(PlayerService.Current(c), await RequestBody.ReadAsync<DuelCreateRequest>(c));
            return Results.Created("/api/v1/duels/" + duel.Id, duel);
        });
        authed.MapGet("/duels/{id:guid}", async (Guid id, HttpContext c, DuelService duels) => Results.Ok(await duels.GetAsync(PlayerService.Current(c), id)));
        authed.MapDelete("/duels/{id:guid}", async (Guid id, HttpContext c, DuelService duels) =>
        {
            await duels.DeclineAsync(PlayerService.Current(c), id);
            return Results.NoContent();
        });

        // ---- classes
        authed.MapGet("/classes", async (HttpContext c, ClassService classes) => Results.Ok(await classes.ListAsync(PlayerService.Current(c))));
        authed.MapPost("/classes", async (HttpContext c, ClassService classes) =>
        {
            var made = await classes.CreateAsync(PlayerService.Current(c), await RequestBody.ReadAsync<ClassCreateRequest>(c));
            return Results.Created("/api/v1/classes/" + made.Id, made);
        });
        authed.MapPost("/classes/join", async (HttpContext c, ClassService classes) =>
            Results.Ok(await classes.JoinAsync(PlayerService.Current(c), (await RequestBody.ReadAsync<ClassJoinRequest>(c)).Code)));
        authed.MapGet("/classes/{id:guid}", async (Guid id, HttpContext c, ClassService classes) => Results.Ok(await classes.GetAsync(PlayerService.Current(c), id)));
        authed.MapGet("/classes/{id:guid}/results", async (Guid id, HttpContext c, ClassService classes) => Results.Ok(await classes.ResultsAsync(PlayerService.Current(c), id)));
        authed.MapGet("/classes/{id:guid}/export", async (Guid id, HttpContext c, ClassService classes) =>
        {
            var (name, csv) = await classes.ExportAsync(PlayerService.Current(c), id);
            c.Response.Headers.ContentDisposition = $"attachment; filename=\"{name}\"";
            return Results.Text(csv, "text/csv", System.Text.Encoding.UTF8);
        });
        authed.MapPost("/classes/{id:guid}/close", async (Guid id, HttpContext c, ClassService classes) =>
        {
            await classes.CloseAsync(PlayerService.Current(c), id);
            return Results.NoContent();
        });
        authed.MapDelete("/classes/{id:guid}/members/me", async (Guid id, HttpContext c, ClassService classes) =>
        {
            await classes.LeaveAsync(PlayerService.Current(c), id);
            return Results.NoContent();
        });
    }

    public static void MapAdmin(this RouteGroupBuilder admin)
    {
        admin.MapPost("/players/{friendCode}/reset-password", async (string friendCode, PlayerService players) =>
            Results.Ok(new { temporaryPassword = await players.ResetPasswordAsync(friendCode) }));
        admin.MapPost("/teacher-codes", async (AdminService service) => Results.Created("/api/v1/admin/teacher-codes", await service.CreateTeacherCodeAsync()));
        admin.MapPost("/players/{friendCode}/ban", async (string friendCode, AdminService service) =>
        {
            await service.SetBanAsync(friendCode, true);
            return Results.NoContent();
        });
        admin.MapDelete("/players/{friendCode}/ban", async (string friendCode, AdminService service) =>
        {
            await service.SetBanAsync(friendCode, false);
            return Results.NoContent();
        });
        // {id} is the number of the question in the database, or its number in the file of a language when ?language= is given
        admin.MapPut("/questions/{id:int}/active", async (int id, string? language, HttpContext c, AdminService service) =>
        {
            await service.SetQuestionActiveAsync(id, language, (await RequestBody.ReadAsync<ActiveRequest>(c)).Active);
            return Results.NoContent();
        });
        admin.MapGet("/runs", async (string? kind, AdminService service) => Results.Ok(await service.RunsAsync(kind)));
    }
}
