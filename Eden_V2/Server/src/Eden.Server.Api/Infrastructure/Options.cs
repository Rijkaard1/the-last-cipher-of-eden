namespace Eden.Server.Api.Infrastructure;

/// <summary>Settings of the game rules on the server (environment variables Game__MinClientVersion and Game__UnlockAll on Render).</summary>
public sealed class GameOptions
{
    public string MinClientVersion { get; set; } = "2.0.0";
    /// <summary>Opens every mode for the demonstration. False in normal use.</summary>
    public bool UnlockAll { get; set; }
}

public sealed class DatabaseOptions
{
    /// <summary>Apply the numbered database scripts when the server starts.</summary>
    public bool MigrateOnStart { get; set; } = true;
}

/// <summary>The first values of section 15.1 of the server design. Tests use small values.</summary>
public sealed class RateLimitOptions
{
    public int ProfileCreatePerHour { get; set; } = 60;       // POST /me, for each IP address (a whole class may share one address)
    public int AccountPerHour { get; set; } = 20;             // POST /me/account, for each IP address
    public int LoginPerMinute { get; set; } = 10;             // POST /auth/login, for each IP address
    public int LoginFailuresPer10Minutes { get; set; } = 5;   // wrong passwords for one username
    public int UnknownKeyPerMinute { get; set; } = 30;        // calls with a key the server does not know, for each IP address
    public int RunsPerMinute { get; set; } = 30;             // POST /runs and POST /sync, for each player key
    public int PlayerPerMinute { get; set; } = 120;           // every other call, for each player key
    public int AnonymousPerMinute { get; set; } = 60;         // calls without a key, for each IP address
    public int FriendRequestsPerDay { get; set; } = 20;       // POST /friends, for each player key
    public int WrongClassCodesPer10Minutes { get; set; } = 10; // wrong codes at POST /classes/join, for each player
}
