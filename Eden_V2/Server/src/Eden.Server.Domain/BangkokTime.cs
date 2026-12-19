namespace Eden.Server.Domain;

/// <summary>
/// Bangkok time (Asia/Bangkok): UTC+7, with no daylight saving. Every date and time of the game follows it
/// (Daily Challenge, today and this week on the boards). A fixed offset is used on purpose, so the server does not depend
/// on the time-zone database of the machine.
/// </summary>
public static class BangkokTime
{
    public static readonly TimeSpan Offset = TimeSpan.FromHours(7);

    public static DateTimeOffset ToBangkok(DateTimeOffset moment) => moment.ToOffset(Offset);

    public static DateTimeOffset Now(TimeProvider clock) => ToBangkok(clock.GetUtcNow());

    /// <summary>The date in Bangkok at this moment (the date of the Daily Challenge).</summary>
    public static DateOnly Today(TimeProvider clock) => DateOnly.FromDateTime(Now(clock).DateTime);

    /// <summary>00:00 in Bangkok of a date.</summary>
    public static DateTimeOffset DayStart(DateOnly date) => new(date.ToDateTime(TimeOnly.MinValue), Offset);

    /// <summary>The Monday of the week that holds the date (a week runs Monday to Sunday).</summary>
    public static DateOnly WeekStart(DateOnly date)
    {
        var back = ((int)date.DayOfWeek + 6) % 7;   // Monday = 0 ... Sunday = 6
        return date.AddDays(-back);
    }
}
