using System.Text.RegularExpressions;

namespace Eden.Server.Data.Content;

/// <summary>
/// A first, <b>provisional</b> placement of the 495 questions of version 1 in a topic and a region, because those files have only a difficulty
/// and a type. Topic: from the type, then from words of the question. Region: each difficulty has two regions (Beginner 1 and 2, Amateur 3
/// and 4, Professional 4 and 5, Legend 5 and 6, and up to 4 Beginner questions about printing go to the prologue); the questions of one
/// difficulty are put in the order of the region where their topic is first taught, and the first half goes to the first region, the second
/// half to the second. So the regions fill evenly and a topic is never placed before its teaching region by more than the band allows.
/// The result is written to the files of Eden_V2/Content, where the team can correct any question by hand; the real question plan replaces this later.
/// </summary>
public static class LegacyPlacement
{
    private static readonly Dictionary<int, int[]> RegionsOfDifficulty = new() { [1] = [1, 2], [2] = [3, 4], [3] = [4, 5], [4] = [5, 6], [5] = [6] };
    private const int PrologueQuestions = 4;

    // the order matters: the first rule that matches wins
    private static readonly (string Topic, Regex Pattern, bool InText)[] Rules =
    [
        ("security", R(@"inject|sanitiz|escap|password|secure|encrypt|xss|malicious|untrusted|csrf"), true),
        ("inheritance", R(@"inherit|extends|super\b|override|subclass|base class|parent class|abstract|interface|trait\b|polymorph"), true),
        ("encapsulation", R(@"\bprivate\b|\bprotected\b|encapsulat|getter|setter|hide .* from outside|access modifier"), true),
        ("classes", R(@"\bclass\b|\bobject\b|constructor|__init__|\bself\b|\bthis\.|instance|\bstruct\b|\bimpl\b"), true),
        ("advanced", R(@"lambda|generator|yield|decorator|closure|async|await|thread|mutex|\bgeneric|template|lifetime|borrow|ownership|macro|pointer|smart pointer|memoiz|iterator|promise|callback|mutable default|nonlocal|\bmove\b"), true),
        ("errors", R(@"exception|try\b|catch|except\b|raise\b|\bthrow|finally|stack trace|error message"), true),
        ("data_handling", R(@"\bjson\b|\bfile\b|\bcsv\b|serializ|parse|stream|database"), true),
        ("sorting", R(@"\bsort|ascending|descending|bubble|quick ?sort"), true),
        ("searching", R(@"search|binary|\bfind the position|look ?up|linear scan"), true),
        ("debugging", R(@"debug|breakpoint|off-by-one|infinite|never stops|unexpected result|still crashes|aliasing"), true),
        ("printing", R(@"shows? text|display|on the screen|comment|reads? a line|typed by the user|read what the user types|keyboard|\binput\b|hello"), true),
        ("functions", R(@"function|\bdef\b|\breturn|parameter|argument|recurs|method|\bimport\b|module|package|library|\binclude\b|\buse\b .*;|require"), true),
        ("strings", R(@"string|substring|slice|concat|upper|lower|character|text of|\blen\(|trim|split|join"), true),
        ("collections", R(@"\blist\b|array|dictionary|\bdict\b|\bmap\b|\bset\b|tuple|vector|queue|stack|hash|index|\bkey\b|element|collection|append|\bgrid\b"), true),
        ("loops", R(@"\bloop|\bfor\b|\bwhile\b|\brange\b|iterate|repeat|\bbreak\b|\bcontinue\b"), true),
        ("conditions", R(@"\bif\b|\belse|condition|\belif\b|switch|boolean|\bbool\b|true|false|&&|\|\||\band\b|\bor\b|\bnot\b|compar"), true),
        ("data_types", R(@"data type|\btype\b|\bint\b|integer|float|double|decimal|\bstr\b|convert|cast|\bnull\b|\bnone\b"), true),
        ("arithmetic", R(@"[+\-*/%]|operator|divide|division|remainder|modulo|\bsum\b|multipl|calculate|power|round"), true),
        ("variables", R(@"variable|assign|declare|constant|\bconst\b|\blet\b|\bvar\b|\bfinal\b|\bmut\b|name of a"), true),
        ("printing", R(@"print|output|display|show|comment|hello|console|echo|writeline|\bsay\b"), false),   // the last rule: "What does this code print?" says nothing about the topic
    ];

    private static readonly (string Topic, Regex Pattern)[] SqlRules =
    [
        ("sql_security", R(@"inject|danger|constraint|\bunique\b|not null|primary key|foreign key|\bcheck\b|never be saved|identif|index|transaction|commit|rollback")),
        ("sql_modify", R(@"\binsert\b|\bupdate\b|\bdelete\b|\bdrop\b|create table|\balter\b|adds a new row|removes the whole")),
        ("sql_subqueries", R(@"\(\s*select|exists|with recursive|\bwith\b .* as \(|subquer")),
        ("sql_joins", R(@"\bjoin\b|links each|link each|many students|many courses|many tags|belongs to one|\bteams?\b table")),
        ("sql_aggregates", R(@"group by|having|count\(|sum\(|avg\(|max\(|min\(|average|\bnumber of rows|how many")),
        ("sql_functions", R(@"function|distinct|coalesce|upper\(|lower\(|length\(|round\(|repeated rows|characters in a name|null instead")),
        ("sql_order", R(@"order by|limit|\band\b|\bor\b|between|\blike\b|\bin \(|sort")),
    ];

    private static Regex R(string pattern) => new(pattern, RegexOptions.IgnoreCase | RegexOptions.CultureInvariant);

    public static string Topic(QuestionDef q)
    {
        if (q.Language == "sql")
        {
            var all = q.Text + "\n" + q.Code + "\n" + string.Join("\n", q.Choices);
            foreach (var (topic, pattern) in SqlRules) if (pattern.IsMatch(q.Text) || pattern.IsMatch(all) && topic != "sql_order") return topic;
            return q.Text.Contains("order", StringComparison.OrdinalIgnoreCase) ? "sql_order" : "sql_select";
        }

        // the type says a lot
        if (q.Type == "CorrectLoop") return "loops";
        if (q.Type == "CorrectDataStructure") return "collections";
        if (q.Type == "CorrectModule") return "functions";

        // the words of the question first, then its code, then the answers
        foreach (var source in new[] { q.Text, q.Code ?? "", string.Join("\n", q.Choices) })
            foreach (var (topic, pattern, inText) in Rules)
            {
                if (!inText && source != string.Join("\n", q.Choices)) continue;   // the print of a program says nothing about its topic
                if (pattern.IsMatch(source)) return topic;
            }
        return q.Difficulty switch { 1 => "variables", 2 => "functions", 3 => "collections", _ => "advanced" };
    }

    /// <summary>Fills in the topic and the region of every question that has none, language by language.</summary>
    public static void Apply(ContentPackage package)
    {
        foreach (var file in package.Languages)
        {
            foreach (var q in file.Questions) q.Topic ??= Topic(q);

            foreach (var group in file.Questions.Where(q => q.Region is null).GroupBy(q => q.Difficulty))
            {
                var members = group.OrderBy(q => ContentCatalog.TopicHomeRegion[q.Topic!]).ThenBy(q => q.Id).ToList();
                if (group.Key == 1)
                    foreach (var q in members.Where(q => ContentCatalog.TopicHomeRegion[q.Topic!] == 0).Take(PrologueQuestions)) q.Region = 0;
                var rest = members.Where(q => q.Region is null).ToList();
                var regions = RegionsOfDifficulty.GetValueOrDefault(group.Key, [6]);
                for (var i = 0; i < rest.Count; i++) rest[i].Region = regions[i * regions.Length / rest.Count];
            }
        }
    }
}
