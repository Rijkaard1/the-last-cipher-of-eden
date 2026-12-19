using Eden.Server.Api.Infrastructure;
using Eden.Server.Data.Runs;

namespace Eden.Server.Api.Services;

/// <summary>The one question bank in memory that the run checker and the Daily Challenge share.</summary>
public sealed class BankProvider(DatabaseGate gate, TimeProvider clock)
{
    private readonly Lazy<QuestionBankCache> _cache = new(() => new QuestionBankCache(gate.Require(), clock));

    public Task<QuestionBank> GetAsync(CancellationToken ct = default) => _cache.Value.GetAsync(ct);

    /// <summary>Load the bank again at the next call (an administrator switched a question off or on).</summary>
    public void Invalidate() => _cache.Value.Invalidate();
}
