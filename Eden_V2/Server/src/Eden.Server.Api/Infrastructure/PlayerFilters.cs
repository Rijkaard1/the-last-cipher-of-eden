using Eden.Server.Api.Services;
using Eden.Server.Domain;

namespace Eden.Server.Api.Infrastructure;

/// <summary>Finds the player by the key of the Authorization header. 401 unknown_key, 403 player_banned, 429 after too many unknown keys.</summary>
public sealed class PlayerAuthFilter(PlayerService players) : IEndpointFilter
{
    public async ValueTask<object?> InvokeAsync(EndpointFilterInvocationContext context, EndpointFilterDelegate next)
    {
        await players.AuthenticateAsync(context.HttpContext);
        return await next(context);
    }
}

/// <summary>Only the role admin passes. The role is read from the database at every call, so a change works at once.</summary>
public sealed class AdminFilter : IEndpointFilter
{
    public async ValueTask<object?> InvokeAsync(EndpointFilterInvocationContext context, EndpointFilterDelegate next)
    {
        if (PlayerService.Current(context.HttpContext).Role != "admin")
            throw new ApiException(new(403, PlayerErrorCodes.Forbidden, "This call is for an administrator."));
        return await next(context);
    }
}
