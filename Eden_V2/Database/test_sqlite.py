"""Tests schema_sqlite.sql with Python's built-in SQLite. Run: python test_sqlite.py"""
import os
import sqlite3

here = os.path.dirname(os.path.abspath(__file__))
db = sqlite3.connect(":memory:")
db.executescript(open(os.path.join(here, "schema_sqlite.sql"), encoding="utf-8").read())
passed = failed = 0


def ok(name, cond):
    global passed, failed
    if cond:
        passed += 1
    else:
        failed += 1
        print("  FAIL:", name)


def refused(name, sql, params=()):
    try:
        db.execute(sql, params)
        ok(name + " (should be refused)", False)
    except sqlite3.IntegrityError:
        ok(name, True)


ok("schema version is 1", db.execute("SELECT value FROM meta WHERE key='schema_version'").fetchone()[0] == "1")
db.execute("INSERT INTO local_profile (id, player_key, name, updated_at) VALUES (1, ?, ?, ?)", ("k" * 43, "Player1234", "2026-12-18"))
ok("a profile starts with no account", db.execute("SELECT username FROM local_profile").fetchone()[0] is None)
db.execute("INSERT INTO local_runs (id, mode_id, language_id, started_at, result, client_version) VALUES ('r1', 1, 1, 'now', 'finished', '2.0.0')")
db.execute("INSERT INTO local_run_answers (run_id, seq, question_id, is_correct, time_ms) VALUES ('r1', 1, 5, 1, 3000)")
db.execute("INSERT INTO outbox (kind, payload, created_at) VALUES ('run', '{}', 'now')")
ok("a new run waits to be sent", db.execute("SELECT sync_state FROM local_runs WHERE id='r1'").fetchone()[0] == "pending")
refused("a second profile row", "INSERT INTO local_profile (id, player_key, name, updated_at) VALUES (2, '" + "k" * 43 + "', 'x', 'now')")
refused("a key that is too short to be safe", "UPDATE local_profile SET player_key = 'short'")
refused("negative coins", "UPDATE local_profile SET coins = -1")
refused("an answer with no question and no program", "INSERT INTO local_run_answers (run_id, seq, is_correct, time_ms) VALUES ('r1', 2, 1, 5)")
refused("an answer for a run that does not exist", "INSERT INTO local_run_answers (run_id, seq, question_id, is_correct, time_ms) VALUES ('zz', 1, 5, 1, 5)")
refused("a run saved twice", "INSERT INTO local_runs (id, mode_id, language_id, started_at, result, client_version) VALUES ('r1', 1, 1, 'now', 'lost', '2.0.0')")
refused("an unknown result", "INSERT INTO local_runs (id, mode_id, language_id, started_at, result, client_version) VALUES ('r2', 1, 1, 'now', 'maybe', '2.0.0')")
refused("5 Bugs in a save", "INSERT INTO local_saves (language_id, region_id, bugs, state, updated_at) VALUES (1, 1, 5, '{}', 'now')")
refused("an unknown outbox kind", "INSERT INTO outbox (kind, payload, created_at) VALUES ('hack', '{}', 'now')")
refused("more correct answers than answers", "INSERT INTO local_topic_stats (language_id, topic_id, answered, correct) VALUES (1, 1, 1, 2)")
db.execute("DELETE FROM local_runs WHERE id='r1'")
ok("deleting a run deletes its answers", db.execute("SELECT count(*) FROM local_run_answers").fetchone()[0] == 0)
print(f"\n{passed} checks passed, {failed} failed")
raise SystemExit(1 if failed else 0)
