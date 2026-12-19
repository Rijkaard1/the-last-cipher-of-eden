-- The Last Cipher of Eden, version 2: migration 004, made while building friends, Duels, classes and administration (server step S6).
-- Run it after 003_content_support.sql. Tested in test_migration_004.js.
--
-- What it adds:
--   * duels.finished_at    the moment when both runs were verified (or the ghost had played); the rewarded wins of a Bangkok day are counted from it
--   * duels.reward_given   the winner got the 100 coins (at most 3 rewarded wins a Bangkok day, so two friends cannot trade wins for coins)
--   * duels.ghost_score    Rook's score and total time in a ghost Duel. Rook's run is not stored as a run, but his two numbers are kept so that the Duel always shows
--     duels.ghost_time_ms  the same result (his chance depends on the rating of the player, and the rating changes)
--   * questions.admin_off  an administrator switched the question off: the importer of the question files does not switch it on again when the server starts
--   * indexes              the lists of Duels, friends and classes of a player
--
-- (Migrations from 003 on do not record themselves: the server's migration runner writes the row in schema_migrations.)

ALTER TABLE duels
    ADD COLUMN finished_at  timestamptz,
    ADD COLUMN reward_given boolean NOT NULL DEFAULT false,
    ADD COLUMN ghost_score   integer CHECK (ghost_score >= 0),
    ADD COLUMN ghost_time_ms integer CHECK (ghost_time_ms >= 0),
    ADD CONSTRAINT duels_ghost_ck CHECK ((ghost_score IS NULL) = (ghost_time_ms IS NULL) AND (ghost_score IS NULL OR is_ghost)),
    ADD CONSTRAINT duels_finished_ck CHECK ((status = 'finished') = (finished_at IS NOT NULL)),
    ADD CONSTRAINT duels_reward_ck CHECK (NOT reward_given OR winner_id IS NOT NULL);

ALTER TABLE questions
    ADD COLUMN admin_off boolean NOT NULL DEFAULT false,
    ADD CONSTRAINT questions_admin_off_ck CHECK (NOT admin_off OR NOT active);

CREATE INDEX duels_challenger_ix ON duels (challenger_id, created_at DESC);
CREATE INDEX duels_wins_ix       ON duels (winner_id, finished_at) WHERE reward_given;
CREATE INDEX friend_links_friend_ix ON friend_links (friend_id);
CREATE INDEX class_members_player_ix ON class_members (player_id);
CREATE INDEX classes_teacher_ix ON classes (teacher_id);
