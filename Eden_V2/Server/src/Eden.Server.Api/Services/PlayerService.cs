using Eden.Core;
using System.Security.Cryptography;
using Eden.Server.Api.Infrastructure;
using Eden.Server.Api.Security;
using Eden.Server.Data;
using Eden.Server.Domain;
using Microsoft.Extensions.Options;

namespace Eden.Server.Api.Services;

public sealed record MeBody(Guid Id, string Name, string FriendCode, string? Username, bool HasAccount, string Role, int Level, int Xp,
    int XpForNextLevel, int Coins, string Rank, string? CostumeCode, int DuelRating, int DailyStreak, IReadOnlyList<string> UnlockedModes);

/// <summary>Players, keys and the optional account (section 5 of the server design). One instance serves the whole server: it holds the throttles.</summary>
public sealed class PlayerService(DatabaseGate gate, PasswordHasher hasher, TimeProvider clock, IOptions<RateLimitOptions> limits, IOptions<GameOptions> game)
{
    private const string PlayerKey = "player", KeyHashKey = "keyHash";

    private readonly FailureThrottle _loginFailures = new(limits.Value.LoginFailuresPer10Minutes, TimeSpan.FromMinutes(10), clock);
    private readonly FailureThrottle _unknownKeys = new(limits.Value.UnknownKeyPerMinute, TimeSpan.FromMinutes(1), clock);

    private PlayerRepository Repo => new(gate.Require());

    public static PlayerRow Current(HttpContext c) => (PlayerRow)c.Items[PlayerKey]!;
    public static string CurrentKeyHash(HttpContext c) => (string)c.Items[KeyHashKey]!;

    /// <summary>The profile as the game reads it. The modes that are open come from the Story regions that the player has won.</summary>
    public async Task<MeBody> ToMeAsync(PlayerRow p)
    {
        var modes = Progression.UnlockedModes(await Repo.WonStoryRegionsAsync(p.Id), game.Value.UnlockAll);
        return new MeBody(p.Id, p.Name, p.FriendCode, p.Username, p.HasAccount, p.Role, p.Level, p.Xp, Progression.XpForNextLevel(p.Level),
            p.Coins, p.RankName, p.CostumeCode, p.DuelRating, p.DailyStreak, modes);
    }

    // ---- the key -------------------------------------------------------------------------------------------------------------

    /// <summary>The key of the Authorization header, or null when the header is missing or is not in the form of a key.</summary>
    public static string? ReadKey(HttpContext c)
    {
        var header = c.Request.Headers.Authorization.ToString();
        if (!header.StartsWith("Bearer ", StringComparison.OrdinalIgnoreCase)) return null;
        var key = header[7..].Trim();
        return PlayerRules.IsValidKey(key) ? key : null;
    }

    /// <summary>The check at the start of every call that needs a player: finds the player by the hash of the key. Never trusts anything else in the request.</summary>
    public async Task AuthenticateAsync(HttpContext c)
    {
        var address = RequestBody.ClientAddress(c);
        if (_unknownKeys.RetryAfter(address) is { } wait) throw RateLimited(wait);
        var key = ReadKey(c);
        var hash = key is null ? null : PlayerRules.HashKey(key);
        var player = hash is null ? null : await Repo.FindByKeyHashAsync(hash);
        if (player is null)
        {
            _unknownKeys.Record(address);
            throw new ApiException(new(401, PlayerErrorCodes.UnknownKey, "The server does not know this player key.",
                "Call POST /me once with this key, then repeat the call."));
        }
        if (player.Banned) throw Banned();
        if (player.Stale) await Repo.TouchAsync(hash!, player.Id);
        c.Items[PlayerKey] = player;
        c.Items[KeyHashKey] = hash;
    }

    /// <summary>For a call that may be made without a key (a leaderboard): the player of the key, or null if there is no key, the key is not known, or the player is banned.</summary>
    public async Task<PlayerRow?> TryAuthenticateAsync(HttpContext c)
    {
        var key = ReadKey(c);
        if (key is null) return null;
        var player = await Repo.FindByKeyHashAsync(PlayerRules.HashKey(key));
        return player is { Banned: false } ? player : null;
    }

    // ---- first contact and profile -------------------------------------------------------------------------------------------

    public async Task<(MeBody Me, bool Created)> IntroduceAsync(HttpContext c, string? name)
    {
        var key = ReadKey(c) ?? throw ApiException.Validation("The request was refused.",
            new Dictionary<string, string> { ["authorization"] = "Send the player key as: Authorization: Bearer <key> (43 characters)." });
        CheckName(name);
        var (player, created) = await Repo.CreateAsync(name!, PlayerRules.HashKey(key), FriendCodes.Generate);
        if (player.Banned) throw Banned();
        return (await ToMeAsync(player), created);
    }

    public async Task<MeBody> RenameAsync(Guid id, string? name)
    {
        CheckName(name);
        await Repo.UpdateNameAsync(id, name!);
        return await ToMeAsync((await Repo.GetAsync(id))!);
    }

    public async Task<MeBody> ReloadAsync(Guid id) => await ToMeAsync((await Repo.GetAsync(id))!);

    private static void CheckName(string? name)
    {
        if (!PlayerRules.IsValidName(name))
            throw ApiException.Validation("The request was refused.", new Dictionary<string, string> { ["name"] = PlayerRules.NameMessage });
        if (!PlayerRules.IsNameAllowed(name!))
            throw new ApiException(new(422, PlayerErrorCodes.NameNotAllowed, "This name is not allowed.", Fields: new Dictionary<string, string> { ["name"] = "Choose another name." }));
    }

    public async Task<MeBody> BecomeTeacherAsync(Guid id, string? code)
    {
        var normalized = PlayerRules.NormalizeCode(code);
        if (!PlayerRules.IsValidTeacherCode(normalized) || await Repo.RedeemTeacherCodeAsync(id, normalized) == RedeemResult.Invalid)
            throw new ApiException(new(422, PlayerErrorCodes.TeacherCodeInvalid, "The teacher code is unknown, used or ended."));
        return await ReloadAsync(id);
    }

    // ---- the optional account ------------------------------------------------------------------------------------------------

    public async Task<MeBody> AddAccountAsync(PlayerRow player, string? username, string? password)
    {
        var fields = new Dictionary<string, string>();
        if (!PlayerRules.IsValidName(username)) fields["username"] = PlayerRules.NameMessage;
        if (PlayerRules.CheckPassword(password, username) is { } problem) fields["password"] = problem;
        if (fields.Count > 0) throw ApiException.Validation("The request was refused.", fields);
        if (player.HasAccount) throw new ApiException(new(409, PlayerErrorCodes.AlreadyHasAccount, "This profile already has an account."));
        var hash = await hasher.HashAsync(password!);
        if (!await Repo.SetAccountAsync(player.Id, username!, hash))
            throw new ApiException(new(409, PlayerErrorCodes.UsernameTaken, "The username is in use."));
        return await ReloadAsync(player.Id);
    }

    public async Task<MeBody> LoginAsync(HttpContext c, string? username, string? password, bool replaceLocal)
    {
        var key = ReadKey(c) ?? throw ApiException.Validation("The request was refused.",
            new Dictionary<string, string> { ["authorization"] = "Send the key of this computer as: Authorization: Bearer <key> (43 characters)." });
        if (string.IsNullOrEmpty(username) || string.IsNullOrEmpty(password) || password.Length > 128)
            throw ApiException.Validation("The request was refused.", new Dictionary<string, string> { ["username"] = "Send the username and the password." });

        var subject = username.ToLowerInvariant();
        if (_loginFailures.RetryAfter(subject) is { } wait) throw RateLimited(wait);

        // an unknown username takes as long as a wrong password, and gets the same answer
        var found = await Repo.FindCredentialsByUsernameAsync(username);
        var good = found is not null && await hasher.VerifyAsync(password, found.PasswordHash);
        if (found is null) await hasher.SpendTimeAsync(password);
        if (!good)
        {
            _loginFailures.Record(subject);
            throw new ApiException(new(401, PlayerErrorCodes.InvalidCredentials, "The username or the password is wrong."));
        }
        _loginFailures.Clear(subject);
        if (found!.Banned) throw Banned();

        if (await Repo.AttachKeyAsync(found.Id, PlayerRules.HashKey(key), replaceLocal) == AttachResult.LocalProgressExists)
            throw new ApiException(new(409, PlayerErrorCodes.LocalProgressExists, "This computer already has progress.",
                "Repeat the call with replaceLocal = true if the player agrees to replace it."));
        return await ReloadAsync(found.Id);
    }

    public async Task LogoutAsync(HttpContext c)
    {
        // without an account the key is the only way back to the profile: refuse, so a profile is never lost by a mistake
        if (!Current(c).HasAccount)
            throw new ApiException(new(409, PlayerErrorCodes.NoAccount, "Add an account first.", "A profile without an account cannot be left."));
        await Repo.RemoveKeyAsync(CurrentKeyHash(c));
    }

    public async Task ChangePasswordAsync(HttpContext c, string? current, string? next)
    {
        var player = Current(c);
        if (!player.HasAccount) throw new ApiException(new(409, PlayerErrorCodes.NoAccount, "This profile has no account."));
        await RequirePasswordAsync(player, current);
        if (PlayerRules.CheckPassword(next, player.Username) is { } problem)
            throw ApiException.Validation("The request was refused.", new Dictionary<string, string> { ["newPassword"] = problem });
        await Repo.ChangePasswordAsync(player.Id, await hasher.HashAsync(next!), CurrentKeyHash(c));
    }

    public async Task DeleteAsync(HttpContext c, string? password)
    {
        var player = Current(c);
        if (player.HasAccount) await RequirePasswordAsync(player, password);
        await Repo.DeleteAsync(player.Id);
    }

    private async Task RequirePasswordAsync(PlayerRow player, string? password)
    {
        var subject = player.Username!.ToLowerInvariant();
        if (_loginFailures.RetryAfter(subject) is { } wait) throw RateLimited(wait);
        var stored = await Repo.GetPasswordHashAsync(player.Id);
        if (string.IsNullOrEmpty(password) || stored is null || !await hasher.VerifyAsync(password, stored))
        {
            _loginFailures.Record(subject);
            throw new ApiException(new(401, PlayerErrorCodes.InvalidCredentials, "The password is wrong."));
        }
        _loginFailures.Clear(subject);
    }

    // ---- administrator ---------------------------------------------------------------------------------------------------------

    private const string TemporaryAlphabet = "ABCDEFGHJKMNPQRSTUVWXYZabcdefghjkmnpqrstuvwxyz23456789";

    /// <summary>Sets a temporary password for a player who lost the password and proved who they are. Returned once; never logged.</summary>
    public async Task<string> ResetPasswordAsync(string friendCode)
    {
        if (!PlayerRules.IsValidFriendCode(friendCode)) throw ApiException.NotFound("No player has this friend code.");
        var temporary = new string(Enumerable.Range(0, 12).Select(_ => TemporaryAlphabet[RandomNumberGenerator.GetInt32(TemporaryAlphabet.Length)]).ToArray());
        switch (await Repo.ResetPasswordAsync(friendCode, await hasher.HashAsync(temporary)))
        {
            case ResetResult.NotFound: throw ApiException.NotFound("No player has this friend code.");
            case ResetResult.NoAccount: throw new ApiException(new(409, PlayerErrorCodes.NoAccount, "This player has no account, so there is no password to reset."));
        }
        return temporary;
    }

    private static ApiException Banned() => new(new(403, PlayerErrorCodes.PlayerBanned, "The player is banned."));
    private static ApiException RateLimited(int seconds) => new(new(429, PlayerErrorCodes.RateLimited, "Too many tries.", RetryAfterSeconds: seconds));
}
