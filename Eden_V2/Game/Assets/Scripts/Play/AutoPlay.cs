using System;
using System.Collections;
using System.IO;
using System.Linq;
using System.Text.Json;
using UnityEngine;

namespace Eden.Game
{
    /// <summary>
    /// A test that the built game plays by itself: <c>EdenSlice.exe -batchmode -nographics -eden-autoplay -eden-result result.json</c>. It walks to each gate, answers the six
    /// questions (one of them wrongly), waits for the answer of the server, writes what happened to the file, and quits. The team uses it to check a build against a real server.
    /// Without the argument it does nothing.
    /// </summary>
    public sealed class AutoPlay : MonoBehaviour
    {
        internal static string? Argument(string name)
        {
            var args = Environment.GetCommandLineArgs();
            var i = Array.IndexOf(args, name);
            return i >= 0 ? (i + 1 < args.Length && !args[i + 1].StartsWith("-") ? args[i + 1] : "") : null;
        }

        private IEnumerator Start()
        {
            if (Argument("-eden-autoplay-fixer") != null) { gameObject.AddComponent<FixerAutoPlay>(); yield break; }   // the mode Code Fixer plays itself
            if (Argument("-eden-autoplay") == null) yield break;
            var resultFile = Argument("-eden-result") is { Length: > 0 } f ? f : "autoplay_result.json";
            var flow = GetComponent<GameFlow>();
            yield return new WaitForSeconds(0.5f);
            var shots = Argument("-eden-screenshots");   // a folder: the game takes a picture of its own screen at the main moments
            if (!string.IsNullOrEmpty(shots)) Directory.CreateDirectory(shots);
            IEnumerator Shot(string name)
            {
                if (string.IsNullOrEmpty(shots)) yield break;
                yield return new WaitForEndOfFrame();
                ScreenCapture.CaptureScreenshot(Path.Combine(shots, name + ".png"));
                yield return new WaitForSecondsRealtime(0.3f);
            }
            var log = new System.Collections.Generic.List<string>();
            yield return Shot("1_village");
            var ok = true;
            for (var gate = 0; gate < StageSession.Gates && ok; gate++)
            {
                var controller = flow.Player!.GetComponent<CharacterController>();
                controller.enabled = false;
                flow.Player.transform.position = flow.Gates[gate].transform.position + new Vector3(0, 0.1f, -2.5f);
                controller.enabled = true;
                yield return null;
                yield return Shot("2_at_gate_" + (gate + 1));
                if (!flow.TryOpenGate()) { log.Add("The gate " + (gate + 1) + " could not be opened."); ok = false; break; }
                for (var n = 0; n < StageSession.QuestionsPerGate; n++)
                {
                    yield return new WaitForSecondsRealtime(0.45f);
                    var current = flow.Session!.Current!;
                    var wrong = gate == 1 && n == 1;
                    if (gate == 0 && n == 0) yield return Shot("3_question");
                    flow.Choose(wrong ? (current.Facts.CorrectIndex + 1) % current.Facts.ChoiceCount : current.Facts.CorrectIndex);
                    yield return null;
                    if (gate == 0 && n == 0 || wrong) yield return Shot(wrong ? "5_wrong_answer" : "4_right_answer");
                    flow.Continue();
                }
            }
            var deadline = Time.realtimeSinceStartup + 120;
            while (ok && !flow.ServerTried && Time.realtimeSinceStartup < deadline) yield return null;

            yield return Shot("6_stage_done");
            var snapshot = flow.Session!.Snapshot;
            var server = flow.ServerResult;
            var result = new
            {
                ok = ok && flow.State == FlowState.StageDone,
                state = flow.State.ToString(), log,
                clientScore = snapshot.Score, clientBugs = snapshot.Bugs, answers = flow.Session.Answered,
                server = server == null ? null : new { server.Status, server.Score, server.XpEarned, server.CoinsEarned, server.RejectReason, runId = server.Id },
                pending = flow.Online!.Client.PendingCount, friendCode = flow.Online.Client.Profile.FriendCode, name = flow.Online.Client.Profile.Name, online = flow.Online.State.ToString(),
            };
            File.WriteAllText(resultFile, JsonSerializer.Serialize(result, new JsonSerializerOptions { WriteIndented = true }));
            Application.Quit(result.ok ? 0 : 1);
        }
    }
}
