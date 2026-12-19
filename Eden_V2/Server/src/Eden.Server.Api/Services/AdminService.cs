using Eden.Server.Api.Infrastructure;
using Eden.Server.Data.Social;
using Eden.Server.Domain;

namespace Eden.Server.Api.Services;

/// <summary>Administration (section 13 of the server design). There is no admin website: the team uses these calls from a small tool. The role admin is checked by the AdminFilter.</summary>
public sealed class AdminService(DatabaseGate gate, BankProvider bank, TimeProvider clock)
{
    public const int TeacherCodeDays = 14;

    private AdminStore Store => new(gate.Require());

    public async Task<TeacherCodeBody> CreateTeacherCodeAsync()
    {
        var expires = clock.GetUtcNow().AddDays(TeacherCodeDays);
        return new TeacherCodeBody(await Store.CreateTeacherCodeAsync(TeacherCodes.Generate, expires), expires);
    }

    public async Task SetBanAsync(string friendCode, bool banned)
    {
        var code = PlayerRules.NormalizeCode(friendCode);
        if (!PlayerRules.IsValidFriendCode(code)) throw ApiException.NotFound("No player has this friend code.");
        switch (await Store.SetBanAsync(code, banned))
        {
            case BanStatus.NotFound: throw ApiException.NotFound("No player has this friend code.");
            case BanStatus.IsAdmin: throw new ApiException(new(409, "cannot_ban_admin", "An administrator cannot be banned."));
        }
    }

    public async Task SetQuestionActiveAsync(int id, string? language, bool? active)
    {
        if (active is null) throw ApiException.Validation("The request was refused.", new Dictionary<string, string> { ["active"] = "This field is required (true or false)." });
        if (language is not null && !Eden.Server.Data.Content.ContentCatalog.LanguageCodes.Contains(language.ToLowerInvariant()))
            throw ApiException.Validation("The request was refused.", new Dictionary<string, string> { ["language"] = "This language is not known." });
        if (await Store.SetQuestionActiveAsync(id, language?.ToLowerInvariant(), active.Value) == QuestionToggle.NotFound)
            throw ApiException.NotFound("There is no question with this number.");
        bank.Invalidate();   // the draws of the Daily Challenge, Duels and classes must stop using it (or start again) now, not at the next restart
    }

    public async Task<IReadOnlyList<AdminRunBody>> RunsAsync(string? kind)
    {
        var rejected = (kind ?? "flagged").ToLowerInvariant() switch
        {
            "rejected" => true, "flagged" => false,
            _ => throw ApiException.Validation("The request was refused.", new Dictionary<string, string> { ["kind"] = "Use rejected or flagged." }),
        };
        return (await Store.RunsAsync(rejected)).Select(r => new AdminRunBody(r.Id, r.PlayerName, r.FriendCode, r.Mode, r.Language, r.Result, r.Score,
            r.Verified ? "verified" : "rejected", r.RejectReason, r.Flag, r.StartedAt, r.CreatedAt)).ToList();
    }
}
