-- The Last Cipher of Eden, version 2: migration 005, made for the question plan (decision D3, 19 Dec 2026).
-- Run it after 004_social_support.sql. Tested in test_migration_005.js.
--
-- What it adds:
--   * questions.tags   a list of marks on a question. The first mark is 'close_choices': the four answers differ by one letter or
--                      symbol, which the fight with the Typo Moth (region 1) needs. The question files may carry "tags": ["close_choices"].
--                      The server accepts only the marks that it knows (ContentCatalog.KnownTags); the database keeps the text array.
--
-- The types fill_blank and predict_output were already in the database type question_type; only the importer had to learn them.

ALTER TABLE questions
    ADD COLUMN tags text[] NOT NULL DEFAULT '{}';

-- (Migrations from 003 on do not record themselves: the server's migration runner writes the row in schema_migrations.)
