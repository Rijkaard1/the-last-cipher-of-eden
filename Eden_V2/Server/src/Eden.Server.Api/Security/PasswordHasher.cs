using System.Security.Cryptography;
using System.Text;
using Konscious.Security.Cryptography;

namespace Eden.Server.Api.Security;

/// <summary>
/// Argon2id with the minimum values that OWASP gives (19 MiB of memory, 2 passes, 1 lane). At most 4 hashes are computed at the same time,
/// so a burst of logins cannot use all the memory of a small server. The text kept in the database is
/// $argon2id$v=19$m=19456,t=2,p=1$salt$hash (the usual format), so the values can be raised later without breaking old hashes.
/// </summary>
public sealed class PasswordHasher
{
    private const int MemoryKiB = 19456, Iterations = 2, Lanes = 1, HashBytes = 32, SaltBytes = 16;
    private readonly SemaphoreSlim _gate = new(4);

    /// <summary>A hash of a password nobody knows, checked when the username is unknown, so the answer takes as long as for a wrong password.</summary>
    private readonly Lazy<string> _dummy;

    public PasswordHasher() => _dummy = new Lazy<string>(() => HashAsync(Convert.ToBase64String(RandomNumberGenerator.GetBytes(24))).GetAwaiter().GetResult());

    public async Task<string> HashAsync(string password)
    {
        var salt = RandomNumberGenerator.GetBytes(SaltBytes);
        var hash = await Compute(password, salt, MemoryKiB, Iterations, Lanes, HashBytes);
        return $"$argon2id$v=19$m={MemoryKiB},t={Iterations},p={Lanes}${B64(salt)}${B64(hash)}";
    }

    public async Task<bool> VerifyAsync(string password, string stored)
    {
        var parts = stored.Split('$', StringSplitOptions.RemoveEmptyEntries);   // argon2id, v=19, m=..,t=..,p=.., salt, hash
        if (parts.Length != 5 || parts[0] != "argon2id") return false;
        var values = parts[2].Split(',').Select(p => p.Split('=')).Where(p => p.Length == 2).ToDictionary(p => p[0], p => int.Parse(p[1]));
        var salt = FromB64(parts[3]);
        var expected = FromB64(parts[4]);
        var actual = await Compute(password, salt, values["m"], values["t"], values["p"], expected.Length);
        return CryptographicOperations.FixedTimeEquals(actual, expected);
    }

    /// <summary>Spends the time of one check on a password that cannot match.</summary>
    public async Task SpendTimeAsync(string password) => await VerifyAsync(password, _dummy.Value);

    private async Task<byte[]> Compute(string password, byte[] salt, int memory, int iterations, int lanes, int bytes)
    {
        await _gate.WaitAsync();
        try
        {
            return await Task.Run(() => new Argon2id(Encoding.UTF8.GetBytes(password))
            {
                Salt = salt, MemorySize = memory, Iterations = iterations, DegreeOfParallelism = lanes,
            }.GetBytes(bytes));
        }
        finally { _gate.Release(); }
    }

    private static string B64(byte[] b) => Convert.ToBase64String(b).TrimEnd('=');
    private static byte[] FromB64(string s) => Convert.FromBase64String(s.PadRight((s.Length + 3) / 4 * 4, '='));
}
