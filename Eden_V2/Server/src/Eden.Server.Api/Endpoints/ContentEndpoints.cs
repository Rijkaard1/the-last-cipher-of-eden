using Eden.Server.Api.Infrastructure;
using Eden.Server.Data.Content;
using Eden.Server.Domain;
using Microsoft.Extensions.Options;

namespace Eden.Server.Api.Endpoints;

/// <summary>The content call of the System group: a new release of the questions, in the question-file format. No player key is needed.</summary>
public static class ContentEndpoints
{
    public static void MapContent(this RouteGroupBuilder api)
    {
        api.MapGet("/content/questions/{language}", async (string language, int? since, DatabaseGate gate, IOptions<GameOptions> game, CancellationToken ct) =>
        {
            var code = language.ToLowerInvariant();
            if (!ContentCatalog.LanguageCodes.Contains(code)) throw ApiException.NotFound("This language is not known.");
            if (since < 0) throw ApiException.Validation("The request was refused.", new Dictionary<string, string> { ["since"] = "Use a content version of 0 or more." });

            var repository = new ContentRepository(gate.Require());
            var info = await repository.FindLanguageAsync(code) ?? throw ApiException.NotFound("This language is not in the database.");
            if (!info.IsReleased && !game.Value.UnlockAll)
                throw new ApiException(new(422, ErrorCodes.LanguageNotReleased, "This language is not released yet."));
            return Results.Ok(await repository.GetSliceAsync(code, since ?? 0));
        });
    }
}
