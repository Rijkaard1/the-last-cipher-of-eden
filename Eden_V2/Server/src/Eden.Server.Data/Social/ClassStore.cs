using Dapper;
using Npgsql;

namespace Eden.Server.Data.Social;

public sealed class ClassRow
{
    public Guid Id { get; set; }
    public Guid TeacherId { get; set; }
    public string TeacherName { get; set; } = "";
    public string Code { get; set; } = "";
    public string Name { get; set; } = "";
    public string Language { get; set; } = "";
    public int RegionFrom { get; set; }
    public int RegionTo { get; set; }
    public int QuestionCount { get; set; }
    public DateTimeOffset? Deadline { get; set; }
    public DateTimeOffset CreatedAt { get; set; }
    /// <summary>Closed by the teacher, or past the deadline.</summary>
    public bool Closed { get; set; }
    /// <summary>The fixed set, as ids of the table questions.</summary>
    public int[] QuestionIds { get; set; } = Array.Empty<int>();
    public int Members { get; set; }
    public bool IsMember { get; set; }
    /// <summary>The verified runs of the asking player in this class, and the best score.</summary>
    public int MyRuns { get; set; }
    public int MyBestScore { get; set; }
}

public sealed class NewClass
{
    public Guid TeacherId { get; set; }
    public string Name { get; set; } = "";
    public string Language { get; set; } = "";
    public int RegionFrom { get; set; }
    public int RegionTo { get; set; }
    public int QuestionCount { get; set; }
    public DateTimeOffset? Deadline { get; set; }
    public int[] QuestionIds { get; set; } = Array.Empty<int>();
}

public sealed class StudentResultRow
{
    public string Name { get; set; } = "";
    public int Runs { get; set; }
    public int BestScore { get; set; }
    public int Answers { get; set; }
    public int CorrectAnswers { get; set; }
    public decimal? AccuracyPercent { get; set; }
}

public sealed class HardQuestionRow
{
    public int QuestionId { get; set; }
    public string Text { get; set; } = "";
    public int Answers { get; set; }
    public decimal CorrectPercent { get; set; }
}

/// <summary>Classes (section 12.3 of the server design).</summary>
public sealed class ClassStore(NpgsqlDataSource dataSource)
{
    static ClassStore() => DapperSetup.Init();

    private const string Select = """
        SELECT c.id, c.teacher_id, t.name AS teacher_name, c.code, c.name, l.code AS language, c.region_from, c.region_to, c.question_count, c.deadline, c.created_at,
               (c.closed_at IS NOT NULL OR (c.deadline IS NOT NULL AND c.deadline <= now())) AS closed, c.question_ids,
               (SELECT count(*)::int FROM class_members m WHERE m.class_id = c.id) AS members,
               EXISTS (SELECT 1 FROM class_members m WHERE m.class_id = c.id AND m.player_id = @me) AS is_member,
               (SELECT count(*)::int FROM runs r WHERE r.class_id = c.id AND r.player_id = @me AND r.verified) AS my_runs,
               (SELECT coalesce(max(r.score), 0)::int FROM runs r WHERE r.class_id = c.id AND r.player_id = @me AND r.verified) AS my_best_score
        FROM classes c JOIN players t ON t.id = c.teacher_id JOIN languages l ON l.id = c.language_id
        """;

    /// <summary>Creates the class with a new code (tried again if the code is taken). Returns the id.</summary>
    public async Task<Guid> CreateAsync(NewClass c, Func<string> newCode)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        for (var attempt = 1; ; attempt++)
        {
            try
            {
                return await conn.ExecuteScalarAsync<Guid>("""
                    INSERT INTO classes (teacher_id, code, name, language_id, region_from, region_to, question_count, deadline, question_ids)
                    VALUES (@TeacherId, @code, @Name, (SELECT id FROM languages WHERE code = @Language), @RegionFrom, @RegionTo, @QuestionCount, @Deadline, @QuestionIds)
                    RETURNING id
                    """, new { c.TeacherId, code = newCode(), c.Name, c.Language, c.RegionFrom, c.RegionTo, c.QuestionCount, c.Deadline, c.QuestionIds });
            }
            catch (PostgresException e) when (e.SqlState == PostgresErrorCodes.UniqueViolation && attempt < 10) { }
        }
    }

    public async Task<ClassRow?> FindAsync(Guid id, Guid me)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return await conn.QuerySingleOrDefaultAsync<ClassRow>(Select + " WHERE c.id = @id", new { id, me });
    }

    public async Task<ClassRow?> FindByCodeAsync(string code, Guid me)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return await conn.QuerySingleOrDefaultAsync<ClassRow>(Select + " WHERE c.code = @code", new { code, me });
    }

    /// <summary>The classes that the player teaches and the classes that the player joined, newest first.</summary>
    public async Task<List<ClassRow>> ListAsync(Guid me)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return (await conn.QueryAsync<ClassRow>(Select + """
             WHERE c.teacher_id = @me OR EXISTS (SELECT 1 FROM class_members m WHERE m.class_id = c.id AND m.player_id = @me)
             ORDER BY c.created_at DESC, c.id
            """, new { me })).ToList();
    }

    /// <summary>True if the player joined now; false if the player was a member already.</summary>
    public async Task<bool> JoinAsync(Guid classId, Guid playerId)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return await conn.ExecuteAsync("INSERT INTO class_members (class_id, player_id) VALUES (@classId, @playerId) ON CONFLICT DO NOTHING", new { classId, playerId }) == 1;
    }

    /// <summary>A student leaves: the student disappears from the list of the teacher, and the earlier runs stay without the class.</summary>
    public async Task LeaveAsync(Guid classId, Guid playerId)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        await using var tx = await conn.BeginTransactionAsync();
        await conn.ExecuteAsync("DELETE FROM class_members WHERE class_id = @classId AND player_id = @playerId", new { classId, playerId }, tx);
        await conn.ExecuteAsync("UPDATE runs SET class_id = NULL WHERE class_id = @classId AND player_id = @playerId", new { classId, playerId }, tx);
        await tx.CommitAsync();
    }

    public async Task CloseAsync(Guid classId)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        await conn.ExecuteAsync("UPDATE classes SET closed_at = now() WHERE id = @classId AND closed_at IS NULL", new { classId });
    }

    /// <summary>One line for each student (Q9; a student who has not played has 0 runs), by name.</summary>
    public async Task<List<StudentResultRow>> StudentsAsync(Guid classId)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return (await conn.QueryAsync<StudentResultRow>("""
            SELECT p.name, count(DISTINCT r.id)::int AS runs, coalesce(max(r.score), 0)::int AS best_score,
                   count(ra.seq)::int AS answers, coalesce(sum(CASE WHEN ra.is_correct THEN 1 ELSE 0 END), 0)::int AS correct_answers,
                   round(100.0 * sum(CASE WHEN ra.is_correct THEN 1 ELSE 0 END) / NULLIF(count(ra.seq), 0), 1) AS accuracy_percent
            FROM class_members cm
            JOIN players p ON p.id = cm.player_id
            LEFT JOIN runs r ON r.class_id = cm.class_id AND r.player_id = cm.player_id AND r.verified
            LEFT JOIN run_answers ra ON ra.run_id = r.id
            WHERE cm.class_id = @classId
            GROUP BY p.id, p.name ORDER BY p.name, p.id
            """, new { classId })).ToList();
    }

    /// <summary>Q10: the questions that were missed most in this class (the worst 10, only those that were missed at least once).</summary>
    public async Task<List<HardQuestionRow>> HardQuestionsAsync(Guid classId)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return (await conn.QueryAsync<HardQuestionRow>("""
            SELECT q.source_id AS question_id, left(q.body, 200) AS text, count(*)::int AS answers,
                   round(100.0 * avg(CASE WHEN ra.is_correct THEN 1 ELSE 0 END), 1) AS correct_percent
            FROM runs r
            JOIN run_answers ra ON ra.run_id = r.id
            JOIN questions q ON q.id = ra.question_id
            WHERE r.class_id = @classId AND r.verified
            GROUP BY q.id, q.source_id, q.body
            HAVING avg(CASE WHEN ra.is_correct THEN 1 ELSE 0 END) < 1
            ORDER BY correct_percent, answers DESC, q.source_id
            LIMIT 10
            """, new { classId })).ToList();
    }
}
