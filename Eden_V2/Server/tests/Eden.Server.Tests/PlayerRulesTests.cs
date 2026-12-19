using Eden.Server.Api.Security;
using Eden.Server.Domain;

namespace Eden.Server.Tests;

public class PlayerRulesTests
{
    [Theory]
    [InlineData("Paing_H", true)]
    [InlineData("abc", true)]
    [InlineData("ab", false)]
    [InlineData("a b c", false)]
    [InlineData("name-with-dash", false)]
    [InlineData("123456789012345678901", false)]   // 21 characters
    [InlineData("Thai_ชื่อ", false)]
    [InlineData("name\n", false)]   // the end of a pattern with $ matches before a last new line; PostgreSQL does not, and refused the name with a 503
    [InlineData("\nname", false)]
    public void Names_follow_the_database_rule(string name, bool valid) => Assert.Equal(valid, PlayerRules.IsValidName(name));

    [Fact]
    public void A_last_new_line_makes_no_code_or_key_valid()
    {
        Assert.True(PlayerRules.IsValidFriendCode("K7MQ4RXD"));
        Assert.False(PlayerRules.IsValidFriendCode("K7MQ4RXD\n"));
        Assert.False(PlayerRules.IsValidTeacherCode("ABCDEFGH\n"));
        Assert.True(PlayerRules.IsValidKey(new string('a', 43)));
        Assert.False(PlayerRules.IsValidKey(new string('a', 43) + "\n"));
    }

    [Theory]
    [InlineData("Player4821", true)]
    [InlineData("The_Admin", false)]
    [InlineData("SuperModerator", false)]
    [InlineData("Eden_Fan", false)]
    [InlineData("Rook", false)]
    [InlineData("Lin", true)]
    public void Names_that_pretend_to_be_the_team_or_the_story_are_refused(string name, bool allowed) => Assert.Equal(allowed, PlayerRules.IsNameAllowed(name));

    [Fact]
    public void A_key_is_43_characters_of_base64url()
    {
        Assert.True(PlayerRules.IsValidKey(new string('a', 43)));
        Assert.True(PlayerRules.IsValidKey("kQ3x0n7V_-kQ3x0n7V_-kQ3x0n7V_-kQ3x0n7V_-abc"));
        Assert.False(PlayerRules.IsValidKey(new string('a', 42)));
        Assert.False(PlayerRules.IsValidKey(new string('a', 44)));
        Assert.False(PlayerRules.IsValidKey(new string('+', 43)));
        Assert.False(PlayerRules.IsValidKey(null));
    }

    [Fact]
    public void A_key_is_stored_as_a_sha256_hash()
    {
        // the well-known SHA-256 of "abc"
        Assert.Equal("ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad", PlayerRules.HashKey("abc"));
        Assert.Matches("^[0-9a-f]{64}$", PlayerRules.HashKey(new string('k', 43)));
    }

    [Theory]
    [InlineData("correct horse", null, true)]
    [InlineData("short", null, false)]
    [InlineData("12345678", null, false)]               // very common
    [InlineData("Password", null, false)]               // very common, in any case
    [InlineData("Paing_Htoo", "paing_htoo", false)]     // the same as the username
    [InlineData("x", null, false)]
    public void Passwords_follow_the_rules_of_the_design(string password, string? username, bool ok) =>
        Assert.Equal(ok, PlayerRules.CheckPassword(password, username) is null);

    [Fact]
    public void A_password_of_129_characters_is_refused_and_128_is_accepted()
    {
        Assert.NotNull(PlayerRules.CheckPassword(new string('a', 129), null));
        Assert.Null(PlayerRules.CheckPassword("Qz" + new string('a', 126), null));
    }

    [Fact]
    public void Friend_codes_have_8_characters_without_the_confusing_ones()
    {
        for (var i = 0; i < 200; i++)
        {
            var code = FriendCodes.Generate();
            Assert.True(PlayerRules.IsValidFriendCode(code), code);
            Assert.DoesNotContain(code, c => "01OIL".Contains(c));
        }
        Assert.Equal(200, Enumerable.Range(0, 200).Select(_ => FriendCodes.Generate()).Distinct().Count());
    }

    [Theory]
    [InlineData(1, 100)]
    [InlineData(10, 550)]
    [InlineData(49, 2500)]
    public void Xp_for_the_next_level_is_the_same_as_in_the_database(int level, int xp) => Assert.Equal(xp, XpRules.ForNextLevel(level));
}

public class FailureThrottleTests
{
    private sealed class Clock : TimeProvider
    {
        public DateTimeOffset Now { get; set; } = new(2026, 12, 18, 9, 0, 0, TimeSpan.Zero);
        public override DateTimeOffset GetUtcNow() => Now;
    }

    [Fact]
    public void After_the_limit_the_subject_waits_until_the_oldest_failure_leaves_the_window()
    {
        var clock = new Clock();
        var t = new FailureThrottle(3, TimeSpan.FromMinutes(10), clock);
        for (var i = 0; i < 3; i++) { Assert.Null(t.RetryAfter("ann")); t.Record("ann"); clock.Now += TimeSpan.FromMinutes(1); }
        Assert.Equal(7 * 60, t.RetryAfter("ann"));           // the first failure was 3 minutes ago: 7 minutes to wait
        clock.Now += TimeSpan.FromMinutes(7);
        Assert.Null(t.RetryAfter("ann"));                    // never locked for good
    }

    [Fact]
    public void Subjects_do_not_affect_each_other_and_success_clears()
    {
        var t = new FailureThrottle(1, TimeSpan.FromMinutes(10), new Clock());
        t.Record("ann");
        Assert.NotNull(t.RetryAfter("ann"));
        Assert.Null(t.RetryAfter("ben"));
        t.Clear("ann");
        Assert.Null(t.RetryAfter("ann"));
    }
}

public class PasswordHasherTests
{
    private readonly PasswordHasher _hasher = new();

    [Fact]
    public async Task A_password_is_stored_as_argon2id_with_the_owasp_minimum_values()
    {
        var hash = await _hasher.HashAsync("correct horse battery");
        Assert.StartsWith("$argon2id$v=19$m=19456,t=2,p=1$", hash);
        Assert.DoesNotContain("correct", hash);
    }

    [Fact]
    public async Task The_right_password_matches_and_a_wrong_one_does_not()
    {
        var hash = await _hasher.HashAsync("correct horse battery");
        Assert.True(await _hasher.VerifyAsync("correct horse battery", hash));
        Assert.False(await _hasher.VerifyAsync("correct horse batter", hash));
        Assert.False(await _hasher.VerifyAsync("anything", "not a hash"));
    }

    [Fact]
    public async Task The_same_password_gets_a_different_salt_each_time()
    {
        Assert.NotEqual(await _hasher.HashAsync("same password"), await _hasher.HashAsync("same password"));
    }

    [Fact]
    public async Task Several_hashes_at_the_same_time_all_finish()
    {
        var all = await Task.WhenAll(Enumerable.Range(0, 8).Select(i => _hasher.HashAsync("password " + i)));
        Assert.Equal(8, all.Distinct().Count());   // 4 at a time, the others wait
    }
}
