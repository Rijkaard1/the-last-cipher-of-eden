namespace Eden.Server.Domain;

/// <summary>The one error body of the API (the style of RFC 9457). The code never changes; the game turns it into a formal English message.</summary>
public sealed record ApiProblem(
    int Status,
    string Code,
    string Title,
    string? Detail = null,
    IReadOnlyDictionary<string, string>? Fields = null,
    int? RetryAfterSeconds = null);

/// <summary>An expected failure of a call. The error middleware turns it into the ApiProblem body.</summary>
public sealed class ApiException(ApiProblem problem) : Exception(problem.Title)
{
    public ApiProblem Problem { get; } = problem;

    public static ApiException NotFound(string detail) => new(new(404, ErrorCodes.NotFound, "The thing was not found.", detail));
    public static ApiException Unavailable(string detail, int retryAfterSeconds = 5) =>
        new(new(503, ErrorCodes.Unavailable, "The server is not ready.", detail, RetryAfterSeconds: retryAfterSeconds));
    public static ApiException Validation(string title, IReadOnlyDictionary<string, string> fields) =>
        new(new(422, ErrorCodes.ValidationFailed, title, Fields: fields));
}

/// <summary>The stable codes (section 4 of the server design). More are added with the calls that use them.</summary>
public static class ErrorCodes
{
    public const string NotFound = "not_found";
    public const string ValidationFailed = "validation_failed";
    public const string PayloadTooLarge = "payload_too_large";
    public const string ClientTooOld = "client_too_old";
    public const string MethodNotAllowed = "method_not_allowed";
    public const string Unavailable = "unavailable";
    public const string ServerError = "server_error";
    public const string LanguageNotReleased = "language_not_released";
}

/// <summary>Codes of the player calls (section 4 of the server design).</summary>
public static class PlayerErrorCodes
{
    public const string UnknownKey = "unknown_key";
    public const string PlayerBanned = "player_banned";
    public const string InvalidCredentials = "invalid_credentials";
    public const string UsernameTaken = "username_taken";
    public const string LocalProgressExists = "local_progress_exists";
    public const string NoAccount = "no_account";
    public const string AlreadyHasAccount = "already_has_account";
    public const string TeacherCodeInvalid = "teacher_code_invalid";
    public const string NameNotAllowed = "name_not_allowed";
    public const string RateLimited = "rate_limited";
    public const string Forbidden = "forbidden";
}
