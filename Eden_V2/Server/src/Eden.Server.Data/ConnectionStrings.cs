using System.Text;

namespace Eden.Server.Data;

public static class ConnectionStrings
{
    /// <summary>
    /// Render gives the database address as a URL (postgres://user:password@host:5432/name). Npgsql wants "Host=...;Username=...".
    /// A text that is already in the Npgsql form is returned as it is.
    /// </summary>
    public static string ToNpgsql(string value)
    {
        if (!value.StartsWith("postgres://", StringComparison.OrdinalIgnoreCase) &&
            !value.StartsWith("postgresql://", StringComparison.OrdinalIgnoreCase))
            return value;

        var uri = new Uri(value);
        var user = uri.UserInfo.Split(':', 2);
        var sb = new StringBuilder();
        sb.Append("Host=").Append(uri.Host);
        if (uri.Port > 0) sb.Append(";Port=").Append(uri.Port);
        sb.Append(";Database=").Append(Uri.UnescapeDataString(uri.AbsolutePath.TrimStart('/')));
        sb.Append(";Username=").Append(Uri.UnescapeDataString(user[0]));
        if (user.Length > 1) sb.Append(";Password=").Append(Uri.UnescapeDataString(user[1]));
        sb.Append(";SSL Mode=Prefer;Trust Server Certificate=true");
        return sb.ToString();
    }
}
