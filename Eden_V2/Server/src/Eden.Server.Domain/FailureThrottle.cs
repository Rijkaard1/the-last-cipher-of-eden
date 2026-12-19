namespace Eden.Server.Domain;

/// <summary>
/// Counts failures of one kind for one subject in a window of time (for example 5 wrong passwords in 10 minutes for one username).
/// Once the limit is reached the subject is refused until the oldest failure leaves the window; it is never locked for good.
/// Memory only: one server instance is enough (section 15 of the design).
/// </summary>
public sealed class FailureThrottle(int limit, TimeSpan window, TimeProvider clock)
{
    private readonly Dictionary<string, Queue<DateTimeOffset>> _failures = new(StringComparer.Ordinal);
    private readonly Lock _lock = new();

    /// <summary>Seconds to wait if the subject has reached the limit, otherwise null.</summary>
    public int? RetryAfter(string subject)
    {
        lock (_lock)
        {
            var q = Prune(subject);
            if (q is null || q.Count < limit) return null;
            var wait = q.Peek() + window - clock.GetUtcNow();
            return Math.Max(1, (int)Math.Ceiling(wait.TotalSeconds));
        }
    }

    public void Record(string subject)
    {
        lock (_lock)
        {
            if (_failures.Count > 20_000) Sweep();
            var q = Prune(subject);
            if (q is null) _failures[subject] = q = new Queue<DateTimeOffset>();
            q.Enqueue(clock.GetUtcNow());
        }
    }

    public void Clear(string subject) { lock (_lock) _failures.Remove(subject); }

    private Queue<DateTimeOffset>? Prune(string subject)
    {
        if (!_failures.TryGetValue(subject, out var q)) return null;
        var from = clock.GetUtcNow() - window;
        while (q.Count > 0 && q.Peek() <= from) q.Dequeue();
        if (q.Count == 0) { _failures.Remove(subject); return null; }
        return q;
    }

    private void Sweep()
    {
        foreach (var key in _failures.Keys.ToList()) Prune(key);
    }
}
