using System;
using System.Collections;
using System.IO;
using System.Linq;
using System.Text.Json;
using UnityEngine;

namespace Eden.Game
{
    /// <summary>
    /// A test that the built game plays by itself: <c>EdenSlice.exe -batchmode -nographics -eden-autoplay-fixer -eden-result result.json</c>. It opens Code Fixer, makes one
    /// mistake on a sound line and one with a wrong fix, repairs all ten programs, waits for the answer of the server, writes what happened to the file, and quits.
    /// With <c>-eden-screenshots folder</c> (and no <c>-nographics</c>) it also takes pictures of its own screen at the main moments. Without the argument it is never added.
    /// </summary>
    public sealed class FixerAutoPlay : MonoBehaviour
    {
        private string? _shots;

        private IEnumerator Shot(string name)
        {
            if (string.IsNullOrEmpty(_shots)) yield break;
            yield return new WaitForEndOfFrame();
            ScreenCapture.CaptureScreenshot(Path.Combine(_shots, name + ".png"));
            yield return new WaitForSecondsRealtime(0.3f);
        }

        private IEnumerator Start()
        {
            var resultFile = AutoPlay.Argument("-eden-result") is { Length: > 0 } f ? f : "autoplay_fixer_result.json";
            _shots = AutoPlay.Argument("-eden-screenshots");
            if (!string.IsNullOrEmpty(_shots)) Directory.CreateDirectory(_shots);
            var flow = GetComponent<GameFlow>();
            var fixer = flow.Fixer!;
            var log = new System.Collections.Generic.List<string>();
            yield return new WaitForSeconds(0.5f);
            yield return Shot("f1_village_prompt");
            var ok = fixer.Begin();
            if (!ok) log.Add("Code Fixer could not be opened.");
            yield return new WaitForSecondsRealtime(0.45f);
            yield return Shot("f2_program");

            for (var n = 0; ok && n < 10 && fixer.Step != FixerStep.Done; n++)
            {
                var session = fixer.Session!;
                if (n == 0)
                {
                    // one mistake on a line without an error, and one with a wrong fix
                    var sound = Enumerable.Range(1, session.Current.File.Lines.Count).First(l => !session.Current.IsFaulty(l) && session.CanSelect(l));
                    fixer.SelectLine(sound);
                    yield return new WaitForSecondsRealtime(0.45f);
                    yield return Shot("f3_sound_line_mistake");
                    var first = session.Current.File.Errors[0];
                    fixer.SelectLine(first.Line);
                    yield return new WaitForSecondsRealtime(0.45f);
                    yield return Shot("f4_fixes");
                    fixer.ChooseFix((first.CorrectFixIndex + 1) % 4);
                    yield return new WaitForSecondsRealtime(0.45f);
                    yield return Shot("f5_wrong_fix");
                }
                foreach (var error in session.Current.File.Errors.ToList())
                {
                    if (session.IsRepaired(error.Line)) continue;
                    if (!fixer.SelectLine(error.Line)) { log.Add("Line " + error.Line + " could not be selected."); ok = false; break; }
                    yield return new WaitForSecondsRealtime(0.45f);
                    if (!fixer.ChooseFix(error.CorrectFixIndex)) { log.Add("The fix of line " + error.Line + " was refused."); ok = false; break; }
                    yield return new WaitForSecondsRealtime(0.45f);
                    if (n == 0 && error == session.Current.File.Errors[0]) yield return Shot("f6_repaired");
                    fixer.Continue();
                    yield return null;
                }
                if (n == 4) yield return Shot("f7_program_5");
            }

            yield return Shot("f8_result_waiting");
            var deadline = Time.realtimeSinceStartup + 120;
            while (ok && !fixer.ServerTried && Time.realtimeSinceStartup < deadline) yield return null;
            yield return Shot("f9_result");
            var s = fixer.Session!.Snapshot;
            var server = fixer.ServerResult;
            var result = new
            {
                ok = ok && fixer.Step == FixerStep.Done && s.Result == "finished",
                state = fixer.Step.ToString(), log,
                clientScore = s.Score, clientCoins = s.Coins, programs = s.FixerProgramsCompleted, mistakes = s.WrongAnswers, attempts = fixer.Session.Attempts,
                server = server == null ? null : new { server.Status, server.Score, server.XpEarned, server.CoinsEarned, server.BoardPosition, server.RejectReason, runId = server.Id },
                pending = flow.Online!.Client.PendingCount, online = flow.Online.State.ToString(),
            };
            File.WriteAllText(resultFile, JsonSerializer.Serialize(result, new JsonSerializerOptions { WriteIndented = true }));
            Application.Quit(result.ok ? 0 : 1);
        }
    }
}
