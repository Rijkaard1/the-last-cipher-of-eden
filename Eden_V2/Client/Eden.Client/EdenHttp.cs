using System;
using System.Collections.Generic;
using System.Net.Http;
using System.Text;
using System.Text.Json;
using System.Threading;
using System.Threading.Tasks;

namespace Eden.Client
{
    /// <summary>One answer of the server that is not an error.</summary>
    internal sealed class HttpAnswer
    {
        public int Status { get; set; }
        public string Body { get; set; } = "";
    }

    internal sealed class ProblemBody
    {
        public int Status { get; set; }
        public string Code { get; set; } = "";
        public string? Title { get; set; }
        public string? Detail { get; set; }
        public Dictionary<string, string>? Fields { get; set; }
        public int? RetryAfterSeconds { get; set; }
    }

    internal static class Json
    {
        public static readonly JsonSerializerOptions Options = new JsonSerializerOptions
        {
            PropertyNamingPolicy = JsonNamingPolicy.CamelCase,
            PropertyNameCaseInsensitive = true,
        };

        public static string Write<T>(T value) => JsonSerializer.Serialize(value, Options);

        public static T Read<T>(string json) where T : class
        {
            var value = JsonSerializer.Deserialize<T>(json, Options);
            return value ?? throw new EdenApiException(500, "server_error", "The answer of the server was empty.", null, null);
        }
    }

    /// <summary>The calls on the wire: the headers, the time limit, and the turning of a failure into <see cref="EdenOfflineException"/> or <see cref="EdenApiException"/>.</summary>
    internal sealed class EdenHttp : IDisposable
    {
        private readonly HttpClient _http;
        private readonly string _version;

        public EdenHttp(string baseUrl, string clientVersion, HttpMessageHandler? handler)
        {
            _http = handler == null ? new HttpClient() : new HttpClient(handler, disposeHandler: false);
            _http.Timeout = System.Threading.Timeout.InfiniteTimeSpan;   // each call has its own limit (a sleeping server needs about a minute)
            _http.BaseAddress = new Uri(baseUrl.TrimEnd('/') + "/");
            _version = clientVersion;
        }

        public async Task<HttpAnswer> SendAsync(HttpMethod method, string path, string? key, string? jsonBody, TimeSpan timeout, CancellationToken ct)
        {
            using var request = new HttpRequestMessage(method, path.TrimStart('/'));
            request.Headers.TryAddWithoutValidation("X-Client-Version", _version);
            if (key != null) request.Headers.TryAddWithoutValidation("Authorization", "Bearer " + key);
            if (jsonBody != null) request.Content = new StringContent(jsonBody, Encoding.UTF8, "application/json");

            using var limit = CancellationTokenSource.CreateLinkedTokenSource(ct);
            limit.CancelAfter(timeout);
            HttpResponseMessage response;
            string text;
            try
            {
                response = await _http.SendAsync(request, limit.Token).ConfigureAwait(false);
                text = await response.Content.ReadAsStringAsync().ConfigureAwait(false);
            }
            catch (OperationCanceledException) when (ct.IsCancellationRequested) { throw; }   // the game cancelled it
            catch (OperationCanceledException e) { throw new EdenOfflineException("time-out after " + (int)timeout.TotalSeconds + " s", e); }
            catch (HttpRequestException e) { throw new EdenOfflineException(e.Message, e); }
            catch (System.IO.IOException e) { throw new EdenOfflineException(e.Message, e); }

            var status = (int)response.StatusCode;
            response.Dispose();
            if (status >= 200 && status < 300) return new HttpAnswer { Status = status, Body = text };

            ProblemBody? problem = null;
            try { problem = JsonSerializer.Deserialize<ProblemBody>(text, Json.Options); } catch (JsonException) { /* not our error shape: a proxy or a sleeping service */ }
            // a service that is asleep, restarting or without its database is "offline" for the game
            if (status == 502 || status == 504 || (status == 503 && (problem == null || problem.Code == "unavailable")))
                throw new EdenOfflineException("the server answered " + status);
            if (problem == null || problem.Code.Length == 0) problem = new ProblemBody { Status = status, Code = status >= 500 ? "server_error" : "validation_failed" };
            throw new EdenApiException(status, problem.Code, problem.Detail ?? problem.Title, problem.Fields, problem.RetryAfterSeconds);
        }

        public void Dispose() => _http.Dispose();
    }
}
