using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

namespace Eden.Server.Domain;

/// <summary>The rules for names, usernames, passwords, keys and codes (section 5 of the server design). The database checks the same formats again.</summary>
public static partial class PlayerRules
{
    [GeneratedRegex(@"\A[A-Za-z0-9_]{3,20}\z")] private static partial Regex NamePattern();
    [GeneratedRegex(@"\A[A-Za-z0-9_-]{43}\z")] private static partial Regex KeyPattern();
    [GeneratedRegex(@"\A[A-Z0-9]{8}\z")] private static partial Regex FriendCodePattern();
    [GeneratedRegex(@"\A[A-Z0-9]{8,16}\z")] private static partial Regex TeacherCodePattern();

    public static bool IsValidName(string? s) => s is not null && NamePattern().IsMatch(s);
    public static bool IsValidKey(string? s) => s is not null && KeyPattern().IsMatch(s);
    public static bool IsValidFriendCode(string? s) => s is not null && FriendCodePattern().IsMatch(s);
    public static string NormalizeCode(string? s) => (s ?? "").Trim().ToUpperInvariant();
    public static bool IsValidTeacherCode(string? s) => s is not null && TeacherCodePattern().IsMatch(s);

    public const string NameMessage = "Use 3 to 20 letters, digits or underscores.";

    /// <summary>SHA-256 of the key as 64 lower-case hexadecimal characters. A key has 256 random bits, so a fast hash is enough.</summary>
    public static string HashKey(string key) => Convert.ToHexStringLower(SHA256.HashData(Encoding.UTF8.GetBytes(key)));

    /// <summary>
    /// Words that a name may not contain (compared in lower case, without underscores). Proposal of the server design: the team keeps this short list
    /// and adds to it. It holds words that would let a player pretend to be the team or a character of the story.
    /// </summary>
    private static readonly string[] RefusedWords =
    [
        "admin", "moderator", "official", "support", "staff", "eden", "keeper", "overlord", "rook", "professorsyntax",
    ];

    public static bool IsNameAllowed(string name)
    {
        var flat = name.Replace("_", "").ToLowerInvariant();
        return !RefusedWords.Any(flat.Contains);
    }

    /// <summary>Returns null when the password is acceptable, otherwise the message. 8 to 128 characters, not the username, not a very common password.</summary>
    public static string? CheckPassword(string? password, string? username)
    {
        if (password is null || password.Length < 8 || password.Length > 128) return "Use 8 to 128 characters.";
        if (username is not null && string.Equals(password, username, StringComparison.OrdinalIgnoreCase)) return "The password must not be the username.";
        if (CommonPasswords.Contains(password.ToLowerInvariant())) return "This password is too common. Choose another.";
        return null;
    }

    private static readonly HashSet<string> CommonPasswords = new(StringComparer.Ordinal)
    {
        "password", "12345678", "123456789", "1234567890", "qwertyui", "qwerty123", "11111111", "iloveyou", "00000000", "87654321",
        "password1", "password12", "password123", "passw0rd", "p@ssw0rd", "p@ssword", "abc12345", "abcd1234", "1q2w3e4r", "1qaz2wsx",
        "qazwsxedc", "zaq12wsx", "letmein1", "welcome1", "welcome123", "monkey123", "dragon123", "football1", "baseball1", "superman1",
        "sunshine1", "princess1", "trustno1", "admin123", "administrator", "changeme", "default1", "testtest", "test1234", "asdfghjk",
        "asdf1234", "qwertyuiop", "1234qwer", "123qweasd", "master123", "login123", "starwars1", "whatever1", "freedom1", "shadow123",
        "michael1", "jennifer1", "charlie1", "computer", "internet", "samsung1", "pokemon1", "minecraft", "fortnite1", "roblox123",
        "thailand", "thailand1", "bangkok1", "bangkok123", "sawadee1", "i love you", "11223344", "12341234", "123123123", "123321123",
        "kasembundit", "eden1234", "cipher123", "lastcipher", "thelastcipher", "python123", "java1234", "csharp123", "coding123", "programmer",
    };
}

/// <summary>Friend codes: 8 characters from letters and digits without the confusing ones (no 0, O, 1, I, L), written K7MQ-4RXD.</summary>
public static class FriendCodes
{
    private const string Alphabet = "ABCDEFGHJKMNPQRSTUVWXYZ23456789";

    public static string Generate()
    {
        Span<char> chars = stackalloc char[8];
        for (var i = 0; i < chars.Length; i++) chars[i] = Alphabet[RandomNumberGenerator.GetInt32(Alphabet.Length)];
        return new string(chars);
    }
}

public static class XpRules
{
    /// <summary>XP needed to go from level L to level L + 1 (the same as the database function xp_for_next_level).</summary>
    public static int ForNextLevel(int level) => 100 + 50 * (level - 1);
}

/// <summary>Class codes: 6 characters from the same letters and digits (no 0, O, 1, I, L), so a student can read them from a board.</summary>
public static class ClassCodes
{
    private const string Alphabet = "ABCDEFGHJKMNPQRSTUVWXYZ23456789";

    public static string Generate()
    {
        Span<char> chars = stackalloc char[6];
        for (var i = 0; i < chars.Length; i++) chars[i] = Alphabet[RandomNumberGenerator.GetInt32(Alphabet.Length)];
        return new string(chars);
    }

    /// <summary>Upper case, without spaces or a dash (a code may be typed as ABC-123).</summary>
    public static string Normalize(string? s) => (s ?? "").Replace("-", "").Replace(" ", "").Trim().ToUpperInvariant();

    public static bool IsValid(string s) => s.Length == 6 && s.All(c => Alphabet.Contains(c));
}

/// <summary>Teacher codes made by an administrator: 12 characters from the same alphabet.</summary>
public static class TeacherCodes
{
    private const string Alphabet = "ABCDEFGHJKMNPQRSTUVWXYZ23456789";

    public static string Generate()
    {
        Span<char> chars = stackalloc char[12];
        for (var i = 0; i < chars.Length; i++) chars[i] = Alphabet[RandomNumberGenerator.GetInt32(Alphabet.Length)];
        return new string(chars);
    }
}
