namespace Eden.Client.Storage
{
    /// <summary>
    /// The database of the game (SQLite) as the client library really uses it. It is C# text and not a file, because Unity does not carry files inside a library.
    /// It follows Database/schema_sqlite.sql (the first design) with the changes written in the first lines.
    /// </summary>
    internal static class ClientSchema
    {
        public const string Sql = @"
-- The Last Cipher of Eden, version 2: the small database inside the game (SQLite), as the client library really uses it.
-- It follows Database/schema_sqlite.sql (the first design: profile with the player key, saves, runs not yet sent, the outbox). What changed while building the client:
--   * names, not numbers, for languages, ranks and costumes (the server speaks in codes, so the game never needs a table of ids);
--   * run_log (a short line for each run, for the history page offline), cache (the last answer of every read call, for the screens offline);
--   * the details of the topics, achievements and inventory are kept by the server and read through the cache, not copied here.
-- The password is never stored. The player key is the only secret in this file.
PRAGMA foreign_keys = ON;

CREATE TABLE meta (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE profile (                      -- exactly one row: the player on this computer
    id             INTEGER PRIMARY KEY CHECK (id = 1),
    player_key     TEXT NOT NULL CHECK (length(player_key) = 43),   -- made at the first start; proves who the player is to the server
    player_id      TEXT,                    -- NULL until the server has been reached for the first time
    friend_code    TEXT,
    name           TEXT NOT NULL,
    name_synced    INTEGER NOT NULL DEFAULT 0,   -- 0 while a new name has not yet reached the server
    introduced     INTEGER NOT NULL DEFAULT 0,   -- 1 after POST /me has worked
    username       TEXT,                    -- NULL until the player adds an account
    role           TEXT NOT NULL DEFAULT 'player',
    level          INTEGER NOT NULL DEFAULT 1,
    xp             INTEGER NOT NULL DEFAULT 0,
    xp_for_next    INTEGER NOT NULL DEFAULT 100,
    coins          INTEGER NOT NULL DEFAULT 0,
    rank           TEXT NOT NULL DEFAULT 'Beginner',
    costume_code   TEXT,
    duel_rating    INTEGER NOT NULL DEFAULT 1000,
    daily_streak   INTEGER NOT NULL DEFAULT 0,
    unlocked_modes TEXT NOT NULL DEFAULT 'story,practice,daily,class',
    updated_at     TEXT NOT NULL
);

CREATE TABLE saves (                        -- the Story save, one for each language
    language   TEXT PRIMARY KEY,
    region_id  INTEGER NOT NULL,
    bugs       INTEGER NOT NULL CHECK (bugs BETWEEN 0 AND 4),
    state      TEXT NOT NULL,               -- JSON
    updated_at TEXT NOT NULL,               -- the time that the game wrote it; the newer save wins
    synced_at  TEXT
);

CREATE TABLE outbox (                       -- everything that still has to be sent to the server, in order
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    kind       TEXT NOT NULL CHECK (kind IN ('run', 'save', 'purchase')),
    payload    TEXT NOT NULL,               -- JSON, exactly as POST /sync wants it
    created_at TEXT NOT NULL,
    attempts   INTEGER NOT NULL DEFAULT 0,
    last_error TEXT
);

CREATE TABLE run_log (                      -- one line for each run played on this computer
    id         TEXT PRIMARY KEY,
    mode       TEXT NOT NULL,
    language   TEXT NOT NULL,
    result     TEXT NOT NULL,
    score      INTEGER NOT NULL DEFAULT 0,  -- what the server calculated, 0 until it has
    started_at TEXT NOT NULL,
    state      TEXT NOT NULL DEFAULT 'pending' CHECK (state IN ('pending', 'verified', 'rejected')),
    reason     TEXT
);

CREATE TABLE cache (                        -- the last answer of each read call
    key        TEXT PRIMARY KEY,
    json       TEXT NOT NULL,
    fetched_at TEXT NOT NULL
);

CREATE TABLE settings (                     -- volume, graphics, keys, subtitle size, and so on
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

INSERT INTO meta (key, value) VALUES ('client_schema_version', '1');
";
    }
}
