using Eden.Server.Api.Infrastructure;
using Eden.Server.Data;
using Eden.Server.Data.Runs;

namespace Eden.Server.Api.Services;

public sealed class AchievementService(DatabaseGate gate)
{
    public async Task<IReadOnlyList<AchievementBody>> ListAsync(PlayerRow player) =>
        (await AchievementStore.ListAsync(gate.Require(), player.Id))
            .Select(a => new AchievementBody(a.Code, a.Name, a.Description, a.Grp, a.CoinReward, a.EarnedAt, a.ProgressCurrent, a.ProgressTarget)).ToList();
}
