-- The Last Cipher of Eden, version 2: keep runs for two years (section 15.2 of the server design).
-- Run it by hand now and then (there is no background job): psql "$DATABASE_URL" -f purge_old_runs.sql
-- Tested in BackupTests (the same text is run against a real PostgreSQL).
--
-- What goes with an old run (by the foreign keys of the schema): its answers, its row in a Daily Challenge board (daily_results)
-- and its entry in a leaderboard (leaderboard_best), because they point to the run. A Duel keeps its result and only loses the link to the run.
-- What stays: the statistics of the topics (topic_stats), the counters of the achievements, the achievements, XP, level, coins and the rating.
-- Take a backup first (Eden.Tools.Backup).
DELETE FROM runs WHERE created_at < now() - interval '2 years';
