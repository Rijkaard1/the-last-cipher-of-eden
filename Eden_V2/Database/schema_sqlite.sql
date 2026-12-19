-- The Last Cipher of Eden, version 2: the small database inside the game (SQLite).
-- It lets the game work offline: results are written here first and sent to the server later (the outbox).
-- Same ids and meanings as schema_postgres.sql; uuids are kept as text.
PRAGMA foreign_keys = ON;

CREATE TABLE meta (                         -- schema version, last sync time, content version of the question files
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE local_profile (                -- exactly one row: the player on this computer. No sign-up is needed; an account is optional.
    id          INTEGER PRIMARY KEY CHECK (id = 1),
    player_key  TEXT NOT NULL CHECK (length(player_key) >= 32),   -- the secret key made at the first start; it proves who the player is to the server
    player_id   TEXT,                       -- the id the server gave; NULL until the server has been reached for the first time
    friend_code TEXT,                       -- 8 characters, given by the server
    name        TEXT NOT NULL,              -- shown on the boards; the player may change it at any time
    username    TEXT,                       -- NULL until the player adds an account (Settings: Protect my progress); the password is never stored here
    level       INTEGER NOT NULL DEFAULT 1 CHECK (level BETWEEN 1 AND 50),
    xp          INTEGER NOT NULL DEFAULT 0 CHECK (xp >= 0),
    coins       INTEGER NOT NULL DEFAULT 0 CHECK (coins >= 0),
    rank_id     INTEGER NOT NULL DEFAULT 1,
    costume_id  INTEGER,
    updated_at  TEXT NOT NULL
);

CREATE TABLE local_saves (                  -- one story save for each language
    language_id INTEGER PRIMARY KEY,
    region_id   INTEGER NOT NULL,
    bugs        INTEGER NOT NULL CHECK (bugs BETWEEN 0 AND 4),
    state       TEXT NOT NULL,              -- JSON
    updated_at  TEXT NOT NULL,
    synced_at   TEXT
);

CREATE TABLE local_inventory (
    item_id  INTEGER PRIMARY KEY,
    quantity INTEGER NOT NULL CHECK (quantity >= 0)
);

CREATE TABLE local_runs (
    id             TEXT PRIMARY KEY,        -- a uuid made by the game: the server can ignore a run it already has
    mode_id        INTEGER NOT NULL,
    language_id    INTEGER NOT NULL,
    region_id      INTEGER,
    band           INTEGER NOT NULL DEFAULT 0,
    class_id       TEXT,
    daily_id       INTEGER,
    seed           INTEGER,
    started_at     TEXT NOT NULL,
    finished_at    TEXT,
    result         TEXT NOT NULL CHECK (result IN ('won', 'lost', 'finished', 'abandoned')),
    score          INTEGER NOT NULL DEFAULT 0 CHECK (score >= 0),
    xp_earned      INTEGER NOT NULL DEFAULT 0,
    coins_earned   INTEGER NOT NULL DEFAULT 0,
    bugs_at_end    INTEGER CHECK (bugs_at_end BETWEEN 0 AND 5),
    duration_s     INTEGER,
    client_version TEXT NOT NULL,
    sync_state     TEXT NOT NULL DEFAULT 'pending' CHECK (sync_state IN ('pending', 'sent', 'verified', 'rejected'))
);
CREATE INDEX local_runs_state_ix ON local_runs (sync_state);

CREATE TABLE local_run_answers (
    run_id      TEXT NOT NULL REFERENCES local_runs (id) ON DELETE CASCADE,
    seq         INTEGER NOT NULL CHECK (seq >= 1),
    question_id INTEGER,
    program_id  INTEGER,
    given       TEXT,
    is_correct  INTEGER NOT NULL CHECK (is_correct IN (0, 1)),
    time_ms     INTEGER NOT NULL CHECK (time_ms >= 0),
    used_hint   INTEGER NOT NULL DEFAULT 0,
    power_up_id INTEGER,
    bug_added   INTEGER NOT NULL DEFAULT 0,
    points      INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (run_id, seq),
    CHECK ((question_id IS NOT NULL) <> (program_id IS NOT NULL))
);

CREATE TABLE local_topic_stats (            -- for the statistics page and the choice of the weakest topic, also offline
    language_id   INTEGER NOT NULL,
    topic_id      INTEGER NOT NULL,
    answered      INTEGER NOT NULL DEFAULT 0,
    correct       INTEGER NOT NULL DEFAULT 0,
    total_time_ms INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (language_id, topic_id),
    CHECK (correct BETWEEN 0 AND answered)
);

CREATE TABLE local_achievements (
    achievement_id INTEGER PRIMARY KEY,
    earned_at      TEXT NOT NULL,
    synced_at      TEXT
);

CREATE TABLE local_counters (
    counter TEXT PRIMARY KEY,
    value   INTEGER NOT NULL DEFAULT 0 CHECK (value >= 0)
);

CREATE TABLE local_settings (               -- volume, graphics, keys, subtitle size, and so on
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE outbox (                       -- everything that still has to be sent to the server, in order
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    kind       TEXT NOT NULL CHECK (kind IN ('run', 'save', 'purchase', 'achievement', 'counter')),
    payload    TEXT NOT NULL,               -- JSON
    created_at TEXT NOT NULL,
    attempts   INTEGER NOT NULL DEFAULT 0,
    last_error TEXT
);

INSERT INTO meta (key, value) VALUES ('schema_version', '1');
