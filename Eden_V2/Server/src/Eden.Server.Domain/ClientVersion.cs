using System.Globalization;

namespace Eden.Server.Domain;

/// <summary>A game version such as 2.0.0 (the header X-Client-Version). Only the three numbers count; a suffix such as -beta is ignored.</summary>
public readonly record struct ClientVersion(int Major, int Minor, int Patch) : IComparable<ClientVersion>
{
    public static bool TryParse(string? text, out ClientVersion version)
    {
        version = default;
        if (string.IsNullOrWhiteSpace(text)) return false;
        var core = text.Trim().Split('-', '+')[0];
        var parts = core.Split('.');
        if (parts.Length is < 2 or > 3) return false;
        var n = new int[3];
        for (var i = 0; i < parts.Length; i++)
            if (!int.TryParse(parts[i], NumberStyles.None, CultureInfo.InvariantCulture, out n[i])) return false;
        version = new ClientVersion(n[0], n[1], n[2]);
        return true;
    }

    public int CompareTo(ClientVersion other)
    {
        var c = Major.CompareTo(other.Major);
        if (c != 0) return c;
        c = Minor.CompareTo(other.Minor);
        return c != 0 ? c : Patch.CompareTo(other.Patch);
    }

    public override string ToString() => $"{Major}.{Minor}.{Patch}";
}
