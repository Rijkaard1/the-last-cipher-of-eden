using System.Security.Cryptography;
using System.Text;
using System.Threading.RateLimiting;
using Eden.Server.Domain;

namespace Eden.Server.Api.Infrastructure;

public static class RateLimits
{
    /// <summary>
    /// Section 15.1 of the server design. A global limit for every call (by key, or by address when there is no key), and named limits for
    /// the calls that make a profile or try a password. Memory only: one server instance is enough.
    /// </summary>
    public static void AddEdenRateLimits(this IServiceCollection services, RateLimitOptions o)
    {
        services.AddRateLimiter(options =>
        {
            options.OnRejected = async (context, _) =>
            {
                var seconds = context.Lease.TryGetMetadata(MetadataName.RetryAfter, out var retry) ? Math.Max(1, (int)Math.Ceiling(retry.TotalSeconds)) : 60;
                await ProblemWriter.WriteAsync(context.HttpContext, new ApiProblem(429, PlayerErrorCodes.RateLimited, "Too many requests.", RetryAfterSeconds: seconds));
            };

            options.GlobalLimiter = PartitionedRateLimiter.Create<HttpContext, string>(c =>
            {
                var header = c.Request.Headers.Authorization.ToString();
                return header.Length > 0
                    ? Window("key:" + ShortHash(header), o.PlayerPerMinute, TimeSpan.FromMinutes(1))
                    : Window("ip:" + RequestBody.ClientAddress(c), o.AnonymousPerMinute, TimeSpan.FromMinutes(1));
            });

            options.AddPolicy("profile-create", c => Window("create:" + RequestBody.ClientAddress(c), o.ProfileCreatePerHour, TimeSpan.FromHours(1)));
            options.AddPolicy("account-create", c => Window("account:" + RequestBody.ClientAddress(c), o.AccountPerHour, TimeSpan.FromHours(1)));
            // 30 runs or syncs a minute for each player key
            options.AddPolicy("runs", c => Window("runs:" + ShortHash(c.Request.Headers.Authorization.ToString()), o.RunsPerMinute, TimeSpan.FromMinutes(1)));
            // 20 friend requests a day for each player key (a day of 24 hours; the memory is cleared when the server restarts)
            options.AddPolicy("friend-requests", c => Window("friends:" + ShortHash(c.Request.Headers.Authorization.ToString()), o.FriendRequestsPerDay, TimeSpan.FromHours(24)));
            options.AddPolicy("login", c => Window("login:" + RequestBody.ClientAddress(c), o.LoginPerMinute, TimeSpan.FromMinutes(1)));
        });
    }

    private static RateLimitPartition<string> Window(string key, int limit, TimeSpan window) =>
        RateLimitPartition.GetFixedWindowLimiter(key, _ => new FixedWindowRateLimiterOptions { PermitLimit = limit, Window = window, QueueLimit = 0 });

    // the key itself is not kept in the limiter
    private static string ShortHash(string s) => Convert.ToHexStringLower(SHA256.HashData(Encoding.UTF8.GetBytes(s)))[..16];
}
