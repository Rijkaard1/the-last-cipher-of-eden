using System.Net;
using System.Net.Http.Json;
using System.Text.Json;
using Eden.Server.Api.Infrastructure;
using Eden.Server.Domain;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Logging.Abstractions;
using Microsoft.Extensions.Options;

namespace Eden.Server.Tests;

/// <summary>The server with no database at all: what must work (and what must fail well) when the database is not there.</summary>
public class ApiWithoutDatabaseTests(WebApplicationFactory<Program> factory) : IClassFixture<WebApplicationFactory<Program>>
{
    private readonly HttpClient _client = factory.WithWebHostBuilder(b => b.UseEnvironment("Testing")).CreateClient();

    [Fact]
    public async Task Health_answers_without_a_database_and_gives_a_request_id()
    {
        var response = await _client.GetAsync("/api/v1/health");
        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        Assert.Equal("ok", (await response.Content.ReadFromJsonAsync<JsonElement>()).GetProperty("status").GetString());
        Assert.True(response.Headers.TryGetValues("X-Request-Id", out var id) && id.Single().Length == 16);
    }

    [Theory]
    [InlineData("/api/v1/health/db")]
    [InlineData("/api/v1/status")]
    public async Task Calls_that_need_the_database_answer_503_with_the_error_shape(string path)
    {
        var response = await _client.GetAsync(path);
        Assert.Equal(HttpStatusCode.ServiceUnavailable, response.StatusCode);
        Assert.Equal("application/problem+json", response.Content.Headers.ContentType?.MediaType);
        var body = await response.Content.ReadFromJsonAsync<JsonElement>();
        Assert.Equal(503, body.GetProperty("status").GetInt32());
        Assert.Equal("unavailable", body.GetProperty("code").GetString());
        Assert.True(response.Headers.Contains("Retry-After"));
    }

    [Fact]
    public async Task An_unknown_path_gets_the_error_shape_not_an_empty_404()
    {
        var response = await _client.GetAsync("/api/v1/nothing-here");
        Assert.Equal(HttpStatusCode.NotFound, response.StatusCode);
        var body = await response.Content.ReadFromJsonAsync<JsonElement>();
        Assert.Equal("not_found", body.GetProperty("code").GetString());
    }

    [Fact]
    public async Task A_wrong_method_gets_the_error_shape()
    {
        var response = await _client.PostAsync("/api/v1/health", new StringContent("{}"));
        Assert.Equal(HttpStatusCode.MethodNotAllowed, response.StatusCode);
        Assert.Equal("method_not_allowed", (await response.Content.ReadFromJsonAsync<JsonElement>()).GetProperty("code").GetString());
    }

    [Fact]
    public async Task A_body_over_256_KB_is_refused_with_413()
    {
        var response = await _client.PostAsync("/api/v1/health", new ByteArrayContent(new byte[300 * 1024]));
        Assert.Equal(HttpStatusCode.RequestEntityTooLarge, response.StatusCode);
        Assert.Equal("payload_too_large", (await response.Content.ReadFromJsonAsync<JsonElement>()).GetProperty("code").GetString());
    }
}

public class MiddlewareTests
{
    private static DefaultHttpContext NewContext()
    {
        var services = new ServiceCollection();
        services.AddOptions<Microsoft.AspNetCore.Http.Json.JsonOptions>();
        var context = new DefaultHttpContext { RequestServices = services.BuildServiceProvider() };
        context.Response.Body = new MemoryStream();
        return context;
    }

    private static async Task<JsonElement> Body(DefaultHttpContext c)
    {
        c.Response.Body.Position = 0;
        return await JsonSerializer.DeserializeAsync<JsonElement>(c.Response.Body);
    }

    [Fact]
    public async Task An_unexpected_failure_is_500_and_does_not_show_its_cause()
    {
        var context = NewContext();
        await new ErrorMiddleware(_ => throw new InvalidOperationException("secret detail"), NullLogger<ErrorMiddleware>.Instance).Invoke(context);
        Assert.Equal(500, context.Response.StatusCode);
        var body = await Body(context);
        Assert.Equal("server_error", body.GetProperty("code").GetString());
        Assert.DoesNotContain("secret", body.ToString());
    }

    [Fact]
    public async Task A_validation_failure_names_the_field()
    {
        var context = NewContext();
        var fields = new Dictionary<string, string> { ["name"] = "Use 3 to 20 letters, digits or underscores." };
        await new ErrorMiddleware(_ => throw ApiException.Validation("The request was refused.", fields), NullLogger<ErrorMiddleware>.Instance).Invoke(context);
        Assert.Equal(422, context.Response.StatusCode);
        Assert.Equal("Use 3 to 20 letters, digits or underscores.", (await Body(context)).GetProperty("fields").GetProperty("name").GetString());
    }

    private static async Task<(int Status, bool NextCalled)> RunFilter(string minimum, string? header)
    {
        var context = NewContext();
        if (header is not null) context.Request.Headers["X-Client-Version"] = header;
        var filter = new ClientVersionFilter(Options.Create(new GameOptions { MinClientVersion = minimum }));
        var called = false;
        await filter.InvokeAsync(new DefaultEndpointFilterInvocationContext(context), _ => { called = true; return ValueTask.FromResult<object?>("ok"); });
        return (context.Response.StatusCode, called);
    }

    [Fact]
    public async Task An_old_game_gets_426() => Assert.Equal((426, false), await RunFilter("2.0.0", "1.9.9"));

    [Fact]
    public async Task A_call_with_no_version_gets_426() => Assert.Equal((426, false), await RunFilter("2.0.0", null));

    [Fact]
    public async Task The_minimum_version_and_newer_pass()
    {
        Assert.True((await RunFilter("2.0.0", "2.0.0")).NextCalled);
        Assert.True((await RunFilter("2.0.0", "2.1.4")).NextCalled);
    }

    [Fact]
    public void Every_time_is_written_with_the_Bangkok_offset()
    {
        var options = new JsonSerializerOptions { Converters = { new BangkokDateTimeOffsetConverter() } };
        var written = JsonSerializer.Serialize(new DateTimeOffset(2026, 12, 18, 9, 30, 0, TimeSpan.Zero), options);
        Assert.Equal("2026-12-18T16:30:00+07:00", JsonSerializer.Deserialize<string>(written));   // (the + is written as \u002B, which is the same text)
        var read = JsonSerializer.Deserialize<DateTimeOffset>("\"2026-12-18T16:30:00+07:00\"", options);
        Assert.Equal(new DateTimeOffset(2026, 12, 18, 9, 30, 0, TimeSpan.Zero), read);
    }
}
