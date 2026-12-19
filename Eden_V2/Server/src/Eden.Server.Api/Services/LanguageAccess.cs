using Eden.Server.Api.Infrastructure;
using Eden.Server.Data.Content;
using Eden.Server.Domain;
using Microsoft.Extensions.Options;

namespace Eden.Server.Api.Services;

/// <summary>A language that is not released gets 422 language_not_released in the online calls (the setting Game__UnlockAll opens all of them for the demonstration).</summary>
public sealed class LanguageAccess(DatabaseGate gate, IOptions<GameOptions> game)
{
    public async Task<string> RequireAsync(string? language)
    {
        var code = (language ?? "").ToLowerInvariant();
        if (!ContentCatalog.LanguageCodes.Contains(code)) throw ApiException.NotFound("This language is not known.");
        var info = await new ContentRepository(gate.Require()).FindLanguageAsync(code) ?? throw ApiException.NotFound("This language is not in the database.");
        if (!info.IsReleased && !game.Value.UnlockAll) throw new ApiException(new(422, ErrorCodes.LanguageNotReleased, "This language is not released yet."));
        return code;
    }
}
