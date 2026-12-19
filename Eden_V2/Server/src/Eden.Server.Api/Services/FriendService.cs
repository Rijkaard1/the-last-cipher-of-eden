using Eden.Server.Api.Infrastructure;
using Eden.Server.Data;
using Eden.Server.Data.Social;
using Eden.Server.Domain;

namespace Eden.Server.Api.Services;

/// <summary>Friends (section 12.1 of the server design).</summary>
public sealed class FriendService(DatabaseGate gate)
{
    private FriendStore Store => new(gate.Require());

    public async Task<FriendListsBody> ListAsync(PlayerRow player)
    {
        var lists = await Store.ListAsync(player.Id);
        static List<FriendBody> Map(IEnumerable<FriendRow> rows) => rows.Select(r => new FriendBody(r.Name, r.FriendCode, r.Level)).ToList();
        return new FriendListsBody(Map(lists.Friends), Map(lists.Received), Map(lists.Sent));
    }

    /// <summary>The player with this friend code. An unknown code and a banned player look the same.</summary>
    internal async Task<PlayerRef> FindAsync(PlayerRow me, string? friendCode, bool allowSelf = false)
    {
        var code = PlayerRules.NormalizeCode(friendCode);
        if (!PlayerRules.IsValidFriendCode(code))
            throw ApiException.Validation("The request was refused.", new Dictionary<string, string> { ["friendCode"] = "Give the friend code of the player (8 letters or digits)." });
        var other = await Store.FindByCodeAsync(code);
        if (other is null || other.Banned) throw ApiException.NotFound("No player has this friend code.");
        if (other.Id == me.Id && !allowSelf)
            throw ApiException.Validation("The request was refused.", new Dictionary<string, string> { ["friendCode"] = "This is your own friend code." });
        return other;
    }

    public async Task SendAsync(PlayerRow me, string? friendCode)
    {
        var other = await FindAsync(me, friendCode);
        switch (await Store.SendAsync(me.Id, other.Id))
        {
            case FriendSendStatus.AlreadyFriends: throw new ApiException(new(409, "already_friends", "The two players are friends already."));
            case FriendSendStatus.RequestExists: throw new ApiException(new(409, "request_exists", "A request to this player is waiting already."));
            case FriendSendStatus.BlockedByMe: throw new ApiException(new(409, "player_blocked", "The player is blocked. Remove the player from the list first."));
            case FriendSendStatus.FriendLimit: throw new ApiException(new(409, "friend_limit", "A player can have at most " + FriendStore.MaxFriends + " friends."));
        }
    }

    public async Task AcceptAsync(PlayerRow me, string friendCode)
    {
        var other = await FindAsync(me, friendCode);
        switch (await Store.AcceptAsync(me.Id, other.Id))
        {
            case FriendAcceptStatus.NoRequest: throw ApiException.NotFound("This player has not sent a request.");
            case FriendAcceptStatus.FriendLimit: throw new ApiException(new(409, "friend_limit", "A player can have at most " + FriendStore.MaxFriends + " friends."));
        }
    }

    public async Task RemoveAsync(PlayerRow me, string friendCode) => await Store.RemoveAsync(me.Id, (await FindAsync(me, friendCode)).Id);

    public async Task BlockAsync(PlayerRow me, string friendCode) => await Store.BlockAsync(me.Id, (await FindAsync(me, friendCode)).Id);

    public Task<bool> AreFriendsAsync(Guid a, Guid b) => Store.AreFriendsAsync(a, b);
}
