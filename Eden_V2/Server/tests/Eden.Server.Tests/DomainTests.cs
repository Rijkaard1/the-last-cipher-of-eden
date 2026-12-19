using Eden.Server.Domain;

namespace Eden.Server.Tests;

public class ClientVersionTests
{
    [Theory]
    [InlineData("2.0.0", 2, 0, 0)]
    [InlineData("2.1", 2, 1, 0)]
    [InlineData("2.0.3-beta.1", 2, 0, 3)]
    [InlineData(" 10.20.30 ", 10, 20, 30)]
    public void Parses_good_versions(string text, int major, int minor, int patch)
    {
        Assert.True(ClientVersion.TryParse(text, out var v));
        Assert.Equal(new ClientVersion(major, minor, patch), v);
    }

    [Theory]
    [InlineData(null)]
    [InlineData("")]
    [InlineData("2")]
    [InlineData("a.b.c")]
    [InlineData("1.2.3.4")]
    [InlineData("-1.0.0")]
    public void Refuses_bad_versions(string? text) => Assert.False(ClientVersion.TryParse(text, out _));

    [Fact]
    public void Compares_by_number_not_by_text()
    {
        ClientVersion.TryParse("2.10.0", out var a);
        ClientVersion.TryParse("2.9.0", out var b);
        Assert.True(a.CompareTo(b) > 0);   // as text, "2.10.0" would come before "2.9.0"
        Assert.Equal(0, a.CompareTo(a));
    }
}

public class BangkokTimeTests
{
    private sealed class FixedClock(DateTimeOffset now) : TimeProvider
    {
        public override DateTimeOffset GetUtcNow() => now;
    }

    [Fact]
    public void The_day_changes_at_17_00_UTC()
    {
        // 16:59 UTC on 17 December is 23:59 in Bangkok: still the 17th. 17:01 UTC is 00:01 on the 18th.
        Assert.Equal(new DateOnly(2026, 12, 17), BangkokTime.Today(new FixedClock(new(2026, 12, 17, 16, 59, 0, TimeSpan.Zero))));
        Assert.Equal(new DateOnly(2026, 12, 18), BangkokTime.Today(new FixedClock(new(2026, 12, 17, 17, 1, 0, TimeSpan.Zero))));
    }

    [Fact]
    public void A_time_is_written_with_the_Bangkok_offset()
    {
        var now = BangkokTime.Now(new FixedClock(new(2026, 12, 18, 9, 30, 0, TimeSpan.Zero)));
        Assert.Equal(TimeSpan.FromHours(7), now.Offset);
        Assert.Equal(16, now.Hour);
    }

    [Fact]
    public void A_day_starts_at_17_00_UTC_of_the_day_before()
    {
        Assert.Equal(new DateTimeOffset(2026, 12, 17, 17, 0, 0, TimeSpan.Zero), BangkokTime.DayStart(new DateOnly(2026, 12, 18)));
    }

    [Theory]
    [InlineData(2026, 12, 14, 2026, 12, 14)]   // a Monday is the start of its own week
    [InlineData(2026, 12, 18, 2026, 12, 14)]   // Friday
    [InlineData(2026, 12, 20, 2026, 12, 14)]   // Sunday belongs to the week that began on Monday the 14th
    [InlineData(2026, 12, 21, 2026, 12, 21)]
    public void A_week_starts_on_Monday(int y, int m, int d, int wy, int wm, int wd) =>
        Assert.Equal(new DateOnly(wy, wm, wd), BangkokTime.WeekStart(new DateOnly(y, m, d)));
}
