-- The Last Cipher of Eden, version 2: migration 003, made while building the question importer and the content call (server step S3).
-- Run it after 002_server_support.sql. Tested in test_migration_003.js.
--
-- What it adds:
--   * programs.description    the text that is shown with the final program ("The Boss Bug has broken the program ...");
--                             the question files of version 1 have it, the first schema had no place for it
--   * questions_version_ix    GET /content/questions/{language}?since=N reads the questions of one language that are newer than a content version

ALTER TABLE programs
    ADD COLUMN description text NOT NULL DEFAULT '';

CREATE INDEX questions_version_ix ON questions (language_id, content_version);

-- (Migrations from 003 on do not record themselves: the server's migration runner writes the row in schema_migrations.)
