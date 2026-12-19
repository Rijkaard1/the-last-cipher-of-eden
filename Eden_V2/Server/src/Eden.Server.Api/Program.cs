using Eden.Server.Api.Endpoints;
using Eden.Server.Api.Infrastructure;
using Eden.Server.Data;
using Eden.Server.Data.Content;
using Eden.Server.Api.Security;
using Eden.Server.Api.Services;
using Microsoft.AspNetCore.HttpOverrides;
using Npgsql;

var builder = WebApplication.CreateBuilder(args);

// Render tells the program which port to use in the variable PORT; without it the program listens on 8080 (local work).
var port = Environment.GetEnvironmentVariable("PORT");
if (builder.Environment.IsEnvironment("Testing")) { /* the test server has no port */ }
else if (!string.IsNullOrEmpty(port)) builder.WebHost.UseUrls($"http://0.0.0.0:{port}");
else if (string.IsNullOrEmpty(Environment.GetEnvironmentVariable("ASPNETCORE_URLS"))) builder.WebHost.UseUrls("http://localhost:8080");

// Logs are one JSON line each, with the request id; Render keeps them. Neither the Authorization header nor a body is ever logged.
builder.Logging.ClearProviders();
builder.Logging.AddJsonConsole(o => o.IncludeScopes = true);

builder.Services.Configure<GameOptions>(builder.Configuration.GetSection("Game"));
builder.Services.Configure<DatabaseOptions>(builder.Configuration.GetSection("Database"));
builder.Services.ConfigureHttpJsonOptions(o =>
{
    o.SerializerOptions.PropertyNamingPolicy = System.Text.Json.JsonNamingPolicy.CamelCase;
    o.SerializerOptions.Converters.Add(new BangkokDateTimeOffsetConverter());
});
builder.Services.Configure<RateLimitOptions>(builder.Configuration.GetSection("RateLimits"));
builder.Services.AddEdenRateLimits(builder.Configuration.GetSection("RateLimits").Get<RateLimitOptions>() ?? new RateLimitOptions());
// Render puts its own proxy in front of the program and tells it the address of the player: trust that header (nothing else can reach the program)
builder.Services.Configure<ForwardedHeadersOptions>(o =>
{
    o.ForwardedHeaders = ForwardedHeaders.XForwardedFor | ForwardedHeaders.XForwardedProto;
    o.KnownIPNetworks.Clear();
    o.KnownProxies.Clear();
});
builder.Services.AddMemoryCache();
builder.Services.AddSingleton(TimeProvider.System);

var connection = builder.Configuration.GetConnectionString("Default");
builder.Services.AddSingleton(_ => new DatabaseGate(string.IsNullOrWhiteSpace(connection) ? null : NpgsqlDataSource.Create(ConnectionStrings.ToNpgsql(connection))));
builder.Services.AddSingleton<ClientVersionFilter>();
builder.Services.AddSingleton<PasswordHasher>();
builder.Services.AddSingleton<PlayerService>();
builder.Services.AddSingleton<RunService>();
builder.Services.AddSingleton<ProfileService>();
builder.Services.AddSingleton<SyncService>();
builder.Services.AddSingleton<BankProvider>();
builder.Services.AddSingleton<LanguageAccess>();
builder.Services.AddSingleton<ShopService>();
builder.Services.AddSingleton<BoardService>();
builder.Services.AddSingleton<DailyService>();
builder.Services.AddSingleton<AchievementService>();
builder.Services.AddSingleton<FriendService>();
builder.Services.AddSingleton<DuelService>();
builder.Services.AddSingleton<ClassService>();
builder.Services.AddSingleton<AdminService>();
builder.Services.AddSingleton<PlayerAuthFilter>();
builder.Services.AddSingleton<AdminFilter>();

var app = builder.Build();

app.UseForwardedHeaders();
app.UseMiddleware<RequestIdMiddleware>();
app.UseMiddleware<ErrorMiddleware>();
app.UseMiddleware<BodyLimitMiddleware>();
// an unknown path or a wrong method has no body of its own: give it the one error shape
app.UseRateLimiter();
app.UseStatusCodePages(ctx => ProblemWriter.WriteAsync(ctx.HttpContext, ProblemWriter.ForStatus(ctx.HttpContext.Response.StatusCode)));

var api = app.MapGroup("/api/v1");
api.MapSystem();
api.MapContent();
// Calls that need the version of the game (X-Client-Version) go in this group
var secured = api.MapGroup("").AddEndpointFilter<ClientVersionFilter>();
secured.MapPlayers();

// Apply the database scripts before the first player call. The database of a sleeping Render plan may need a moment: try for a minute.
var gate = app.Services.GetRequiredService<DatabaseGate>();
if (gate.DataSource is not null && builder.Configuration.GetValue("Database:MigrateOnStart", true))
{
    var runner = new MigrationRunner(gate.DataSource, app.Services.GetRequiredService<ILogger<MigrationRunner>>());
    var folder = Path.Combine(AppContext.BaseDirectory, "migrations");
    for (var attempt = 1; ; attempt++)
    {
        try { await runner.RunAsync(folder); break; }
        catch (Exception e) when (e is NpgsqlException or TimeoutException or System.Net.Sockets.SocketException && attempt < 12)
        {
            app.Logger.LogWarning("The database is not ready (try {Attempt} of 12): {Message}", attempt, e.Message);
            await Task.Delay(TimeSpan.FromSeconds(5));
        }
    }
}

// Import the question files that are shipped with the server. It can run at every start: what has not changed is not touched.
var contentFolder = builder.Configuration["Content:Folder"] ?? Path.Combine(AppContext.BaseDirectory, "content");
if (gate.DataSource is not null && builder.Configuration.GetValue("Content:ImportOnStart", true) && Directory.Exists(Path.Combine(contentFolder, "questions")))
{
    var package = QuestionFileReader.ReadFolder(Path.Combine(contentFolder, "questions"));
    foreach (var issue in package.Issues) app.Logger.LogWarning("Content: {Issue}", issue.ToString());
    if (package.HasErrors) throw new InvalidOperationException("The question files have errors, so the server does not start.");
    var report = await new ContentImporter(gate.DataSource).ImportAsync(package, ContentImporter.ReadManifest(Path.Combine(contentFolder, "questions")));
    app.Logger.LogInformation("Content version {Version}: {Changed} changes, {Total} questions checked", report.ContentVersion, report.Changed, package.QuestionCount);
}

app.Run();

public partial class Program;
