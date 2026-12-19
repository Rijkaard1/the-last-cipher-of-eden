-- The Last Cipher of Eden, version 2: server database (PostgreSQL 15 or newer).
-- Run this file first, then seed_postgres.sql. Tested with PGlite (PostgreSQL in WebAssembly): see test_schema.js.
-- Design notes: ../Design/Eden_V2_Database_Design.pdf
--
-- Rules followed everywhere:
--   * keys: small reference tables use a smallint id; tables that players create use a uuid made by the server or the game
--   * every time is a timestamptz (an exact moment); the days of the game (Daily Challenge, today's board, the week) follow
--     Bangkok time (Asia/Bangkok, UTC+7, no daylight saving), through the functions bangkok_today() and bangkok_day_start()
--   * what the game must never accept is blocked by CHECK, UNIQUE and FOREIGN KEY, not only by the server code
--   * nobody has to open an account to play: a player is found by the hash of a secret key that the game keeps in its save file;
--     a player may add a username and a password later (an optional account) to recover the profile on another computer
--   * deleting a player deletes all the data of the player (ON DELETE CASCADE): the "delete my data" button

-- =====================================================================================================
-- 1. Types
-- =====================================================================================================
CREATE TYPE player_role    AS ENUM ('player', 'teacher', 'admin');
CREATE TYPE item_kind      AS ENUM ('power_up', 'costume');
CREATE TYPE question_type  AS ENUM ('multiple_choice', 'find_error', 'correct_module', 'correct_loop',
                                    'correct_data_structure', 'quick', 'fill_blank', 'order_lines',
                                    'predict_output', 'fix_line');
CREATE TYPE program_kind   AS ENUM ('final', 'fixer');
CREATE TYPE run_result     AS ENUM ('won', 'lost', 'finished', 'abandoned');
CREATE TYPE friend_status  AS ENUM ('pending', 'accepted', 'blocked');
CREATE TYPE duel_status    AS ENUM ('created', 'sent', 'finished', 'expired');

-- =====================================================================================================
-- 2. Reference data (small tables, filled by seed_postgres.sql)
-- =====================================================================================================
CREATE TABLE ranks (
    id           smallint PRIMARY KEY,
    name         text     NOT NULL UNIQUE,
    earned_after text     NOT NULL               -- what the player has to finish
);

CREATE TABLE languages (
    id          smallint PRIMARY KEY,
    code        text     NOT NULL UNIQUE,        -- python, java, csharp, ...
    name        text     NOT NULL,
    wave        smallint NOT NULL CHECK (wave BETWEEN 1 AND 3),   -- release wave (design document, section 16)
    is_released boolean  NOT NULL DEFAULT false
);

CREATE TABLE regions (                            -- 0 prologue, 1 to 6 the regions, 7 the finale
    id                    smallint     PRIMARY KEY CHECK (id BETWEEN 0 AND 7),
    code                  text         NOT NULL UNIQUE,
    name                  text         NOT NULL,
    difficulty_multiplier numeric(3,1) NOT NULL CHECK (difficulty_multiplier > 0),
    time_limit_s          smallint     CHECK (time_limit_s IS NULL OR time_limit_s > 0),   -- NULL = no timer
    hint_rule             text         NOT NULL CHECK (hint_rule IN ('free', 'shop', 'none')),
    question_count        smallint     NOT NULL CHECK (question_count >= 0)
);

CREATE TABLE modes (
    id              smallint PRIMARY KEY,
    code            text     NOT NULL UNIQUE,
    name            text     NOT NULL,
    unlock_rule     text     NOT NULL,
    has_leaderboard boolean  NOT NULL,
    needs_online    boolean  NOT NULL
);

CREATE TABLE topics (
    id        smallint PRIMARY KEY,
    code      text     NOT NULL UNIQUE,
    name      text     NOT NULL,
    region_id smallint NOT NULL REFERENCES regions (id)   -- the region where the topic is taught first
);

CREATE TABLE content_versions (                   -- one number for each release of the question files
    version      integer     PRIMARY KEY,
    published_at timestamptz NOT NULL DEFAULT now(),
    note         text
);

CREATE TABLE items (                              -- power-ups and costumes sold by Mira
    id        smallint  PRIMARY KEY,
    code      text      NOT NULL UNIQUE,
    kind      item_kind NOT NULL,
    name      text      NOT NULL,
    price     integer   CHECK (price IS NULL OR price > 0),
    for_sale  boolean   NOT NULL DEFAULT true,
    max_carry smallint  CHECK (max_carry IS NULL OR max_carry > 0),     -- power-ups only
    CHECK (for_sale = (price IS NOT NULL)),                              -- not for sale = no price
    CHECK ((kind = 'power_up') = (max_carry IS NOT NULL))
);

CREATE TABLE achievements (
    id          smallint PRIMARY KEY,
    code        text     NOT NULL UNIQUE,
    name        text     NOT NULL,
    description text     NOT NULL,
    grp         text     NOT NULL CHECK (grp IN ('story', 'skill', 'collection', 'modes', 'fun')),
    coin_reward smallint NOT NULL DEFAULT 0 CHECK (coin_reward >= 0)
);

-- =====================================================================================================
-- 3. Players (an account is optional)
-- =====================================================================================================
-- Nobody has to sign up. The game makes a long random key on its first start and keeps it in its save file; the server
-- stores only a hash of the key (table player_keys) and finds the player by it. A player may later protect the progress
-- with a username and a password (username and password_hash are then filled together): the player can log in on another
-- computer, which adds the key of that computer to the same profile. The name is only shown on boards: it is not unique.
-- The username is private and is used only to log in. Friends find each other by the friend code.
CREATE TABLE players (
    id            uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
    name          text        NOT NULL CHECK (name ~ '^[A-Za-z0-9_]{3,20}$'),
    friend_code   text        NOT NULL UNIQUE CHECK (friend_code ~ '^[A-Z0-9]{8}$'),
    username      text        CHECK (username ~ '^[A-Za-z0-9_]{3,20}$'),               -- NULL until the player adds an account
    password_hash text,                                                                -- a hash only (Argon2id); never the password
    role          player_role NOT NULL DEFAULT 'player',
    created_at    timestamptz NOT NULL DEFAULT now(),
    last_seen_at  timestamptz,
    banned_at     timestamptz,
    level         smallint    NOT NULL DEFAULT 1    CHECK (level BETWEEN 1 AND 50),
    xp            integer     NOT NULL DEFAULT 0    CHECK (xp >= 0),
    coins         integer     NOT NULL DEFAULT 0    CHECK (coins >= 0),
    rank_id       smallint    NOT NULL DEFAULT 1    REFERENCES ranks (id),
    costume_id    smallint    REFERENCES items (id),
    duel_rating   smallint    NOT NULL DEFAULT 1000 CHECK (duel_rating BETWEEN 0 AND 4000),
    daily_streak  smallint    NOT NULL DEFAULT 0    CHECK (daily_streak >= 0),
    last_daily_on date,                              -- a Bangkok date
    updated_at    timestamptz NOT NULL DEFAULT now(),
    CHECK ((username IS NULL) = (password_hash IS NULL))
);
CREATE UNIQUE INDEX players_username_lower_uq ON players (lower(username));          -- Rook and rook are the same name; NULLs are free

CREATE TABLE player_keys (                        -- one row for each computer that the player uses (the server keeps at most 5)
    key_hash     text        PRIMARY KEY CHECK (key_hash ~ '^[0-9a-f]{64}$'),   -- SHA-256 of the key; never the key itself
    player_id    uuid        NOT NULL REFERENCES players (id) ON DELETE CASCADE,
    created_at   timestamptz NOT NULL DEFAULT now(),
    last_used_at timestamptz
);
CREATE INDEX player_keys_player_ix ON player_keys (player_id);

CREATE TABLE teacher_codes (                      -- a teacher needs a code given out by the course supervisors
    code       text        PRIMARY KEY CHECK (code ~ '^[A-Z0-9]{8,16}$'),
    created_at timestamptz NOT NULL DEFAULT now(),
    expires_at timestamptz NOT NULL,
    used_by    uuid        REFERENCES players (id) ON DELETE SET NULL,
    used_at    timestamptz,
    CHECK ((used_by IS NULL) = (used_at IS NULL))
);

-- the worn costume must be an item of the kind costume
CREATE FUNCTION check_costume() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.costume_id IS NOT NULL
       AND NOT EXISTS (SELECT 1 FROM items WHERE id = NEW.costume_id AND kind = 'costume') THEN
        RAISE EXCEPTION 'costume_id % is not a costume', NEW.costume_id;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER players_costume BEFORE INSERT OR UPDATE OF costume_id ON players
    FOR EACH ROW EXECUTE FUNCTION check_costume();

-- =====================================================================================================
-- 4. Content: questions and programs
-- =====================================================================================================
CREATE TABLE questions (
    id              integer       GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    language_id     smallint      NOT NULL REFERENCES languages (id),
    source_id       integer       NOT NULL,        -- the id inside the question file of that language
    region_id       smallint      NOT NULL REFERENCES regions (id),
    topic_id        smallint      NOT NULL REFERENCES topics (id),
    type            question_type NOT NULL,
    body            text          NOT NULL,
    code            text,
    choices         jsonb,                          -- an array of answers; NULL for order_lines
    correct         jsonb         NOT NULL,         -- the index of the right answer, or the right order of the lines
    hint            text,
    explanation     text          NOT NULL,
    difficulty      smallint      NOT NULL DEFAULT 1 CHECK (difficulty BETWEEN 1 AND 5),
    content_version integer       NOT NULL REFERENCES content_versions (version),
    active          boolean       NOT NULL DEFAULT true,
    UNIQUE (language_id, source_id),
    CHECK (choices IS NULL OR jsonb_typeof(choices) = 'array'),
    CHECK ((type = 'order_lines') OR choices IS NOT NULL)
);
CREATE INDEX questions_draw_ix ON questions (language_id, region_id) WHERE active;
CREATE INDEX questions_topic_ix ON questions (language_id, topic_id) WHERE active;

CREATE TABLE programs (                           -- the Overlord's final programs and the Code Fixer programs
    id              integer      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    language_id     smallint     NOT NULL REFERENCES languages (id),
    kind            program_kind NOT NULL,
    title           text         NOT NULL,
    program_lines   jsonb        NOT NULL CHECK (jsonb_typeof(program_lines) = 'array'),
    errors          jsonb        NOT NULL CHECK (jsonb_typeof(errors) = 'array'),   -- [{line, fixes[], correct_fix, clue}]
    passcode        text,                           -- final programs only: what the repaired program prints
    difficulty      smallint     NOT NULL DEFAULT 1 CHECK (difficulty BETWEEN 1 AND 5),
    content_version integer      NOT NULL REFERENCES content_versions (version),
    active          boolean      NOT NULL DEFAULT true,
    UNIQUE (language_id, kind, title),
    CHECK ((kind = 'final') = (passcode IS NOT NULL))
);

-- =====================================================================================================
-- 5. Classes and the daily challenge (needed by runs)
-- =====================================================================================================
CREATE TABLE classes (
    id             uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
    teacher_id     uuid        NOT NULL REFERENCES players (id) ON DELETE CASCADE,
    code           text        NOT NULL UNIQUE CHECK (code ~ '^[A-Z0-9]{6}$'),
    name           text        NOT NULL CHECK (length(name) BETWEEN 1 AND 60),
    language_id    smallint    NOT NULL REFERENCES languages (id),
    region_from    smallint    NOT NULL REFERENCES regions (id),
    region_to      smallint    NOT NULL REFERENCES regions (id),
    question_count smallint    NOT NULL DEFAULT 10 CHECK (question_count BETWEEN 5 AND 50),
    deadline       timestamptz,
    created_at     timestamptz NOT NULL DEFAULT now(),
    closed_at      timestamptz,
    CHECK (region_from <= region_to)
);

CREATE FUNCTION check_teacher() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM players WHERE id = NEW.teacher_id AND role IN ('teacher', 'admin')) THEN
        RAISE EXCEPTION 'player % is not a teacher', NEW.teacher_id;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER classes_teacher BEFORE INSERT OR UPDATE OF teacher_id ON classes
    FOR EACH ROW EXECUTE FUNCTION check_teacher();

CREATE TABLE class_members (
    class_id  uuid        NOT NULL REFERENCES classes (id) ON DELETE CASCADE,
    player_id uuid        NOT NULL REFERENCES players (id) ON DELETE CASCADE,
    joined_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (class_id, player_id)
);

CREATE TABLE daily_challenges (
    id             integer     GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    challenge_date date        NOT NULL,
    language_id    smallint    NOT NULL REFERENCES languages (id),
    seed           bigint      NOT NULL,
    question_ids   integer[]   NOT NULL CHECK (cardinality(question_ids) = 10),
    UNIQUE (challenge_date, language_id)
);

-- =====================================================================================================
-- 6. Runs and answers
-- =====================================================================================================
CREATE TABLE runs (
    id            uuid        PRIMARY KEY,           -- made by the game, so sending a run twice cannot count it twice
    player_id     uuid        NOT NULL REFERENCES players (id) ON DELETE CASCADE,
    mode_id       smallint    NOT NULL REFERENCES modes (id),
    language_id   smallint    NOT NULL REFERENCES languages (id),
    region_id     smallint    REFERENCES regions (id),
    band          smallint    NOT NULL DEFAULT 0 CHECK (band BETWEEN 0 AND 3),   -- Time Attack and Duel: 1 to 3; else 0
    class_id      uuid        REFERENCES classes (id) ON DELETE SET NULL,
    daily_id      integer     REFERENCES daily_challenges (id) ON DELETE SET NULL,
    seed          bigint,
    started_at    timestamptz NOT NULL,
    finished_at   timestamptz,
    result        run_result  NOT NULL,
    score         integer     NOT NULL DEFAULT 0 CHECK (score >= 0),
    xp_earned     integer     NOT NULL DEFAULT 0 CHECK (xp_earned >= 0),
    coins_earned  integer     NOT NULL DEFAULT 0 CHECK (coins_earned >= 0),
    bugs_at_end   smallint    CHECK (bugs_at_end BETWEEN 0 AND 5),
    duration_s    integer     CHECK (duration_s >= 0),
    client_version text       NOT NULL,
    verified      boolean     NOT NULL DEFAULT false,   -- true after the server has recomputed the score from the answers
    reject_reason text,
    created_at    timestamptz NOT NULL DEFAULT now(),
    CHECK (finished_at IS NULL OR finished_at >= started_at),
    CHECK (NOT verified OR reject_reason IS NULL)
);
CREATE INDEX runs_player_ix   ON runs (player_id, started_at DESC);
CREATE INDEX runs_board_ix    ON runs (mode_id, language_id, band, score DESC) WHERE verified;
CREATE INDEX runs_class_ix    ON runs (class_id) WHERE class_id IS NOT NULL;
CREATE INDEX runs_recent_ix   ON runs (finished_at) WHERE verified;

CREATE TABLE run_answers (
    run_id      uuid      NOT NULL REFERENCES runs (id) ON DELETE CASCADE,
    seq         smallint  NOT NULL CHECK (seq >= 1),
    question_id integer   REFERENCES questions (id),
    program_id  integer   REFERENCES programs (id),
    given       jsonb,                                  -- what the player chose
    is_correct  boolean   NOT NULL,
    time_ms     integer   NOT NULL CHECK (time_ms >= 0),
    used_hint   boolean   NOT NULL DEFAULT false,
    power_up_id smallint  REFERENCES items (id),
    bug_added   boolean   NOT NULL DEFAULT false,
    points      integer   NOT NULL DEFAULT 0 CHECK (points >= 0),
    PRIMARY KEY (run_id, seq),
    CHECK ((question_id IS NOT NULL) <> (program_id IS NOT NULL))     -- exactly one of the two
);
CREATE INDEX run_answers_question_ix ON run_answers (question_id) WHERE question_id IS NOT NULL;

-- =====================================================================================================
-- 7. Saves, inventory and purchases
-- =====================================================================================================
CREATE TABLE saves (                              -- the cloud save of the Story: one for each player and language
    player_id   uuid        NOT NULL REFERENCES players (id) ON DELETE CASCADE,
    language_id smallint    NOT NULL REFERENCES languages (id),
    region_id   smallint    NOT NULL REFERENCES regions (id),     -- the camp that was reached last
    bugs        smallint    NOT NULL CHECK (bugs BETWEEN 0 AND 4),
    state       jsonb       NOT NULL,                 -- map pieces, epilogue progress and other small details
    updated_at  timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (player_id, language_id)
);

CREATE TABLE inventory (
    player_id uuid     NOT NULL REFERENCES players (id) ON DELETE CASCADE,
    item_id   smallint NOT NULL REFERENCES items (id),
    quantity  smallint NOT NULL CHECK (quantity >= 0),
    PRIMARY KEY (player_id, item_id)
);

CREATE TABLE purchases (                          -- a record of every purchase, kept for checking
    id         bigint      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    player_id  uuid        NOT NULL REFERENCES players (id) ON DELETE CASCADE,
    item_id    smallint    NOT NULL REFERENCES items (id),
    quantity   smallint    NOT NULL DEFAULT 1 CHECK (quantity > 0),
    price_paid integer     NOT NULL CHECK (price_paid >= 0),
    bought_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX purchases_player_ix ON purchases (player_id, bought_at DESC);

-- =====================================================================================================
-- 8. Achievements and statistics
-- =====================================================================================================
CREATE TABLE player_achievements (
    player_id      uuid        NOT NULL REFERENCES players (id) ON DELETE CASCADE,
    achievement_id smallint    NOT NULL REFERENCES achievements (id),
    earned_at      timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (player_id, achievement_id)
);

CREATE TABLE player_counters (                    -- counters that achievements read, for example bugs_driven_out
    player_id uuid   NOT NULL REFERENCES players (id) ON DELETE CASCADE,
    counter   text   NOT NULL CHECK (counter ~ '^[a-z_]{3,40}$'),
    value     bigint NOT NULL DEFAULT 0 CHECK (value >= 0),
    PRIMARY KEY (player_id, counter)
);

CREATE TABLE topic_stats (                        -- a summary kept up to date when a run is saved: it feeds the statistics page
    player_id     uuid     NOT NULL REFERENCES players (id) ON DELETE CASCADE,
    language_id   smallint NOT NULL REFERENCES languages (id),
    topic_id      smallint NOT NULL REFERENCES topics (id),
    answered      integer  NOT NULL DEFAULT 0 CHECK (answered >= 0),
    correct       integer  NOT NULL DEFAULT 0,
    total_time_ms bigint   NOT NULL DEFAULT 0 CHECK (total_time_ms >= 0),
    PRIMARY KEY (player_id, language_id, topic_id),
    CHECK (correct BETWEEN 0 AND answered)
);

-- =====================================================================================================
-- 9. Leaderboards and the daily challenge
-- =====================================================================================================
CREATE TABLE leaderboard_best (                   -- the best verified score of a player in one board
    mode_id     smallint    NOT NULL REFERENCES modes (id),
    language_id smallint    NOT NULL REFERENCES languages (id),
    band        smallint    NOT NULL DEFAULT 0,
    player_id   uuid        NOT NULL REFERENCES players (id) ON DELETE CASCADE,
    score       integer     NOT NULL CHECK (score >= 0),
    run_id      uuid        NOT NULL REFERENCES runs (id) ON DELETE CASCADE,
    achieved_at timestamptz NOT NULL,
    PRIMARY KEY (mode_id, language_id, band, player_id)
);
CREATE INDEX leaderboard_best_score_ix ON leaderboard_best (mode_id, language_id, band, score DESC);

CREATE TABLE daily_results (
    daily_id     integer     NOT NULL REFERENCES daily_challenges (id) ON DELETE CASCADE,
    player_id    uuid        NOT NULL REFERENCES players (id) ON DELETE CASCADE,
    run_id       uuid        NOT NULL UNIQUE REFERENCES runs (id) ON DELETE CASCADE,
    score        integer     NOT NULL CHECK (score >= 0),
    total_time_ms integer    NOT NULL CHECK (total_time_ms >= 0),
    completed_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (daily_id, player_id)               -- one attempt each day for each language
);

-- =====================================================================================================
-- 10. Friends and duels
-- =====================================================================================================
CREATE TABLE friend_links (
    player_id  uuid          NOT NULL REFERENCES players (id) ON DELETE CASCADE,
    friend_id  uuid          NOT NULL REFERENCES players (id) ON DELETE CASCADE,
    status     friend_status NOT NULL DEFAULT 'pending',
    created_at timestamptz   NOT NULL DEFAULT now(),
    PRIMARY KEY (player_id, friend_id),
    CHECK (player_id <> friend_id)
);

CREATE TABLE duels (
    id                uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
    challenger_id     uuid        NOT NULL REFERENCES players (id) ON DELETE CASCADE,
    opponent_id       uuid        REFERENCES players (id) ON DELETE SET NULL,
    is_ghost          boolean     NOT NULL DEFAULT false,     -- the opponent is a recorded run of Rook
    language_id       smallint    NOT NULL REFERENCES languages (id),
    band              smallint    NOT NULL CHECK (band BETWEEN 1 AND 3),
    seed              bigint      NOT NULL,
    status            duel_status NOT NULL DEFAULT 'created',
    created_at        timestamptz NOT NULL DEFAULT now(),
    expires_at        timestamptz NOT NULL,
    challenger_run_id uuid        REFERENCES runs (id) ON DELETE SET NULL,
    opponent_run_id   uuid        REFERENCES runs (id) ON DELETE SET NULL,
    winner_id         uuid        REFERENCES players (id) ON DELETE SET NULL,
    rating_change     smallint    CHECK (rating_change BETWEEN -24 AND 24),
    CHECK (opponent_id IS NULL OR opponent_id <> challenger_id),
    CHECK (expires_at > created_at),
    CHECK (NOT is_ghost OR opponent_id IS NULL)             -- a ghost duel has no human opponent
);
CREATE INDEX duels_opponent_ix ON duels (opponent_id, status) WHERE status = 'sent';

-- =====================================================================================================
-- 11. Functions and views
-- =====================================================================================================
-- XP needed to go from level L to level L + 1 (design document, section 3.4)
CREATE FUNCTION xp_for_next_level(level integer) RETURNS integer LANGUAGE sql IMMUTABLE AS
$$ SELECT 100 + 50 * (level - 1) $$;

-- Bangkok time: the Daily Challenge, "today" and "this week" all use the Bangkok date (UTC+7)
CREATE FUNCTION bangkok_today() RETURNS date LANGUAGE sql STABLE AS
$$ SELECT (now() AT TIME ZONE 'Asia/Bangkok')::date $$;

CREATE FUNCTION bangkok_day_start(d date) RETURNS timestamptz LANGUAGE sql STABLE AS      -- 00:00 in Bangkok of that date
$$ SELECT d::timestamp AT TIME ZONE 'Asia/Bangkok' $$;

CREATE FUNCTION bangkok_week_start() RETURNS date LANGUAGE sql STABLE AS                 -- the Monday of this week
$$ SELECT date_trunc('week', now() AT TIME ZONE 'Asia/Bangkok')::date $$;

-- the leaderboard with a position for each player
CREATE VIEW v_leaderboard AS
SELECT b.mode_id, m.code AS mode, b.language_id, l.code AS language, b.band,
       p.name, p.level, b.score, b.achieved_at,
       rank() OVER (PARTITION BY b.mode_id, b.language_id, b.band ORDER BY b.score DESC, b.achieved_at) AS position
FROM leaderboard_best b
JOIN modes m     ON m.id = b.mode_id
JOIN languages l ON l.id = b.language_id
JOIN players p   ON p.id = b.player_id
WHERE p.banned_at IS NULL;

-- accuracy for each topic: the statistics page and the choice of the weakest topic
CREATE VIEW v_topic_accuracy AS
SELECT s.player_id, s.language_id, s.topic_id, t.code AS topic,
       s.answered, s.correct,
       round(100.0 * s.correct / NULLIF(s.answered, 0), 1) AS accuracy_percent,
       round(s.total_time_ms / 1000.0 / NULLIF(s.answered, 0), 1) AS average_seconds
FROM topic_stats s
JOIN topics t ON t.id = s.topic_id;

-- what the teacher sees: one line for each student of a class
CREATE VIEW v_class_results AS
SELECT c.id AS class_id, c.name AS class_name, p.name,
       count(r.id) AS runs, coalesce(max(r.score), 0) AS best_score,
       coalesce(sum(CASE WHEN ra.is_correct THEN 1 ELSE 0 END), 0) AS correct_answers,
       count(ra.seq) AS answers,
       round(100.0 * sum(CASE WHEN ra.is_correct THEN 1 ELSE 0 END) / NULLIF(count(ra.seq), 0), 1) AS accuracy_percent
FROM classes c
JOIN class_members cm ON cm.class_id = c.id
JOIN players p        ON p.id = cm.player_id
LEFT JOIN runs r         ON r.class_id = c.id AND r.player_id = cm.player_id AND r.verified
LEFT JOIN run_answers ra ON ra.run_id = r.id
GROUP BY c.id, c.name, p.name;

-- the board of one daily challenge
CREATE VIEW v_daily_board AS
SELECT d.id AS daily_id, d.challenge_date, d.language_id, p.name, r.score, r.total_time_ms,
       rank() OVER (PARTITION BY d.id ORDER BY r.score DESC, r.total_time_ms) AS position
FROM daily_results r
JOIN daily_challenges d ON d.id = r.daily_id
JOIN players p          ON p.id = r.player_id
WHERE p.banned_at IS NULL;

-- the questions that most players miss (for the teacher and for tuning the content)
CREATE VIEW v_hard_questions AS
SELECT q.id AS question_id, q.language_id, q.region_id, q.topic_id,
       count(*) AS answers, round(100.0 * avg(CASE WHEN ra.is_correct THEN 1 ELSE 0 END), 1) AS correct_percent
FROM run_answers ra
JOIN questions q ON q.id = ra.question_id
GROUP BY q.id, q.language_id, q.region_id, q.topic_id
HAVING count(*) >= 20;
