-- The Last Cipher of Eden, version 2: migration 002, made while designing the server API
-- (../Design/Eden_V2_Server_Design.pdf, section 14). Run it after schema_postgres.sql and seed_postgres.sql.
-- Tested in test_migration_002.js.
--
-- What it adds:
--   * schema_migrations      which numbered scripts have been run (promised in the database design, section 11)
--   * classes.question_ids   the set of a class is fixed when the teacher creates the class, so every student plays the same set
--   * duels.question_ids     the same for a Duel: both players must get the very same questions, even if the bank grows in between
--   * purchases.client_id    the game makes this id, so a purchase made offline and sent twice is counted once
--   * runs.claims            what the game reported that the answer log cannot prove (coins and flies collected in the world),
--                            kept for checking; the server caps these by the limits of the region
--   * runs.flag              a short note when a verified run looks strange (for an administrator to review); NULL for normal runs

CREATE TABLE schema_migrations (
    version    text        PRIMARY KEY,
    applied_at timestamptz NOT NULL DEFAULT now()
);
INSERT INTO schema_migrations (version) VALUES ('001_schema_postgres'), ('001_seed_postgres'), ('002_server_support');

ALTER TABLE classes
    ADD COLUMN question_ids integer[],
    ADD CONSTRAINT classes_question_ids_ck CHECK (question_ids IS NULL OR cardinality(question_ids) = question_count);

ALTER TABLE duels
    ADD COLUMN question_ids integer[],
    ADD CONSTRAINT duels_question_ids_ck CHECK (question_ids IS NULL OR cardinality(question_ids) = 10);

ALTER TABLE purchases
    ADD COLUMN client_id uuid UNIQUE;

ALTER TABLE runs
    ADD COLUMN claims jsonb CHECK (claims IS NULL OR jsonb_typeof(claims) = 'object'),
    ADD COLUMN flag   text  CHECK (flag IS NULL OR flag ~ '^[a-z_]{3,40}$');
CREATE INDEX runs_flag_ix ON runs (created_at DESC) WHERE flag IS NOT NULL;
