-- The Last Cipher of Eden, version 2: the main queries of the server (PostgreSQL).
-- $1, $2 ... are values the server fills in. Each query is tested in test_queries.js.

-- Q1. After a run is saved: add its answers to the topic statistics of the player
INSERT INTO topic_stats (player_id, language_id, topic_id, answered, correct, total_time_ms)
SELECT r.player_id, r.language_id, q.topic_id, count(*), sum(CASE WHEN ra.is_correct THEN 1 ELSE 0 END), sum(ra.time_ms)
FROM runs r
JOIN run_answers ra ON ra.run_id = r.id
JOIN questions q    ON q.id = ra.question_id
WHERE r.id = $1
GROUP BY r.player_id, r.language_id, q.topic_id
ON CONFLICT (player_id, language_id, topic_id) DO UPDATE
SET answered      = topic_stats.answered + EXCLUDED.answered,
    correct       = topic_stats.correct + EXCLUDED.correct,
    total_time_ms = topic_stats.total_time_ms + EXCLUDED.total_time_ms;

-- Q2. After the server has checked a run: keep only the best score of the player in the board
INSERT INTO leaderboard_best (mode_id, language_id, band, player_id, score, run_id, achieved_at)
SELECT mode_id, language_id, band, player_id, score, id, coalesce(finished_at, started_at)
FROM runs WHERE id = $1 AND verified
ON CONFLICT (mode_id, language_id, band, player_id) DO UPDATE
SET score = EXCLUDED.score, run_id = EXCLUDED.run_id, achieved_at = EXCLUDED.achieved_at
WHERE EXCLUDED.score > leaderboard_best.score;

-- Q3. The leaderboard of one mode and language: the top 50
SELECT position, name, level, score FROM v_leaderboard
WHERE mode = $1 AND language = $2 AND band = $3
ORDER BY position LIMIT 50;

-- Q4. The board of today or of this week: best verified run of each player since 00:00 in Bangkok.
--     $4 is the first day of the period, a Bangkok date: bangkok_today() for "today", bangkok_week_start() for "this week"
SELECT p.name, max(r.score) AS score
FROM runs r JOIN players p ON p.id = r.player_id
WHERE r.verified AND r.mode_id = $1 AND r.language_id = $2 AND r.band = $3
  AND r.finished_at >= bangkok_day_start($4::date) AND p.banned_at IS NULL
GROUP BY p.name, p.id ORDER BY score DESC LIMIT 50;

-- Q5. The board of the friends of one player (accepted friends and the player)
SELECT p.name, b.score
FROM leaderboard_best b JOIN players p ON p.id = b.player_id
WHERE b.mode_id = $1 AND b.language_id = $2 AND b.band = $3
  AND (b.player_id = $4 OR b.player_id IN (SELECT friend_id FROM friend_links WHERE player_id = $4 AND status = 'accepted'))
ORDER BY b.score DESC;

-- Q6. The weakest topic of a player in one language (at least 10 answers)
SELECT topic, accuracy_percent FROM v_topic_accuracy
WHERE player_id = $1 AND language_id = $2 AND answered >= 10
ORDER BY accuracy_percent, answered DESC LIMIT 1;

-- Q7. Draw 24 questions of a region for a run; about a third from the weakest topics of the player
(SELECT q.id FROM questions q
 LEFT JOIN topic_stats s ON s.topic_id = q.topic_id AND s.language_id = q.language_id AND s.player_id = $3
 WHERE q.language_id = $1 AND q.region_id = $2 AND q.active
 ORDER BY (coalesce(s.correct, 0)::numeric / NULLIF(s.answered, 0)) NULLS LAST, random() LIMIT 8)
UNION
(SELECT q.id FROM questions q
 WHERE q.language_id = $1 AND q.region_id = $2 AND q.active
 ORDER BY random() LIMIT 40)
LIMIT 24;

-- Q8. The Daily Challenge result of a player and the board of the day
SELECT position, name, score, total_time_ms FROM v_daily_board WHERE daily_id = $1 ORDER BY position LIMIT 50;

-- Q9. What a teacher sees for one class
SELECT name, runs, best_score, answers, accuracy_percent FROM v_class_results WHERE class_id = $1 ORDER BY name;

-- Q10. The questions that students of a class missed most (for the teacher)
SELECT q.id, q.body, count(*) AS answers, round(100.0 * avg(CASE WHEN ra.is_correct THEN 1 ELSE 0 END), 1) AS correct_percent
FROM runs r
JOIN run_answers ra ON ra.run_id = r.id
JOIN questions q    ON q.id = ra.question_id
WHERE r.class_id = $1 AND r.verified
GROUP BY q.id, q.body
ORDER BY correct_percent, answers DESC LIMIT 10;

-- Q11. A purchase, done in one step: the coins go down, the item goes into the inventory, and it is written down
WITH paid AS (
    UPDATE players SET coins = coins - $3, updated_at = now()
    WHERE id = $1 AND coins >= $3 RETURNING id
), added AS (
    INSERT INTO inventory (player_id, item_id, quantity)
    SELECT id, $2, 1 FROM paid
    ON CONFLICT (player_id, item_id) DO UPDATE SET quantity = inventory.quantity + 1
    RETURNING player_id
)
INSERT INTO purchases (player_id, item_id, price_paid) SELECT player_id, $2, $3 FROM added;
