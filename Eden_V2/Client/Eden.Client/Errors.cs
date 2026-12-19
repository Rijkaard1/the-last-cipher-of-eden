using System;
using System.Collections.Generic;

namespace Eden.Client
{
    /// <summary>The server answered, and the answer was an error. <see cref="Code"/> never changes; <see cref="Message"/> is formal English that the game may show to the player.</summary>
    public sealed class EdenApiException : Exception
    {
        public EdenApiException(int status, string code, string? detail, IReadOnlyDictionary<string, string>? fields, int? retryAfterSeconds)
            : base(ErrorMessages.ForCode(code, status))
        {
            Status = status; Code = code; Detail = detail; Fields = fields; RetryAfterSeconds = retryAfterSeconds;
        }

        public int Status { get; }
        public string Code { get; }
        public string? Detail { get; }
        /// <summary>For a refused form: the problem of each field (text for the team, not for the player).</summary>
        public IReadOnlyDictionary<string, string>? Fields { get; }
        public int? RetryAfterSeconds { get; }
    }

    /// <summary>The server could not be reached (no network, a time-out, or a service that is asleep or down). The game goes on offline.</summary>
    public sealed class EdenOfflineException : Exception
    {
        public EdenOfflineException(string reason, Exception? inner = null)
            : base("The server cannot be reached. The game continues offline, and results are sent later.", inner)
        {
            Reason = reason;
        }

        /// <summary>For the log of the team.</summary>
        public string Reason { get; }
    }

    /// <summary>The formal English sentences for the stable codes of the server (section 4 of the server design).</summary>
    public static class ErrorMessages
    {
        private static readonly Dictionary<string, string> Codes = new Dictionary<string, string>
        {
            ["unknown_key"] = "The server does not recognise this player. The game will introduce the player again.",
            ["player_banned"] = "This player has been banned.",
            ["invalid_credentials"] = "The username or the password is incorrect.",
            ["username_taken"] = "This username is already in use. Please choose another.",
            ["already_has_account"] = "This player already has an account.",
            ["no_account"] = "This action needs an account. Please protect the progress with a username and a password first.",
            ["local_progress_exists"] = "This computer already has progress. Logging in will replace it. Do you wish to continue?",
            ["forbidden"] = "This action is not allowed for this player.",
            ["not_found"] = "The requested item was not found.",
            ["run_id_taken"] = "This result belongs to another player.",
            ["already_friends"] = "These players are already friends.",
            ["request_exists"] = "A friend request to this player is already waiting.",
            ["player_blocked"] = "This player is blocked. Please remove the block first.",
            ["friend_limit"] = "The limit of 200 friends has been reached.",
            ["own_class"] = "The teacher of a class cannot join it as a student.",
            ["class_closed"] = "This class is closed.",
            ["payload_too_large"] = "The request is too large.",
            ["validation_failed"] = "Some of the information is not valid. Please check it and try again.",
            ["teacher_code_invalid"] = "The teacher code is not valid. It may be unknown, used, or expired.",
            ["name_not_allowed"] = "This name is not allowed. Please choose another.",
            ["language_not_released"] = "This language is not available yet.",
            ["insufficient_coins"] = "There are not enough coins for this purchase.",
            ["carry_limit"] = "The player cannot carry more of this power-up.",
            ["already_owned"] = "The player already owns this costume.",
            ["not_for_sale"] = "This item is not for sale.",
            ["not_owned"] = "The player does not own this costume.",
            ["purchase_id_taken"] = "This purchase belongs to another player.",
            ["client_too_old"] = "This version of the game is too old. Please update the game.",
            ["rate_limited"] = "Too many requests were sent. Please wait a moment and try again.",
            ["mode_locked"] = "This mode is not open yet. Please finish more chapters of the story.",
            ["not_friends"] = "A Duel needs a friend. Please send a friend request first.",
            ["not_enough_questions"] = "There are not enough questions for this choice yet.",
            ["duel_finished"] = "This Duel is finished.",
            ["cannot_ban_admin"] = "An administrator cannot be banned.",
            ["method_not_allowed"] = "The request was not understood.",
            ["unavailable"] = "The server is not ready. Please try again in a moment.",
            ["server_error"] = "The server failed. Please try again later.",
        };

        public static string ForCode(string code, int status)
        {
            if (Codes.TryGetValue(code, out var text)) return text;
            return status >= 500 ? Codes["server_error"] : "The request could not be completed.";
        }

        private static readonly Dictionary<string, string> Rejections = new Dictionary<string, string>
        {
            ["mode_locked"] = "This result was not counted because the mode is not open yet.",
            ["replay_mismatch"] = "This result was not counted because it does not match the rules of the game.",
            ["content_outdated"] = "This result was not counted because the questions have been updated. Please update the questions and play again.",
            ["set_mismatch"] = "This result was not counted because it does not use the questions of the challenge.",
            ["daily_already_played"] = "The Daily Challenge was already played today. The first result is kept.",
            ["daily_date_mismatch"] = "This result was not counted because it was not played on the date of the challenge.",
            ["duel_expired"] = "This Duel has ended, so the result was not counted.",
            ["duel_already_played"] = "This Duel was already played by this player.",
            ["duel_not_yours"] = "This Duel does not belong to this player.",
            ["class_closed"] = "This class is closed, so the result was not counted.",
            ["class_not_member"] = "This player has not joined the class, so the result was not counted.",
            ["too_fast"] = "This result was not counted because some answers were given too quickly.",
            ["timeline_impossible"] = "This result was not counted because its times are not possible.",
        };

        /// <summary>A short formal sentence for the reason why the server did not count a run.</summary>
        public static string ForRejection(string? reason) =>
            reason != null && Rejections.TryGetValue(reason, out var text) ? text : "This result was not counted because it could not be verified.";
    }
}
