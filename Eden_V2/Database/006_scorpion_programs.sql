-- Chapter 6 programs have passcodes and remain separate from the Overlord finale.
-- The runner applies this script in one transaction. PostgreSQL only permits
-- use of the new enum literal after commit, so test the existing fixer value.
ALTER TYPE program_kind ADD VALUE 'scorpion';

ALTER TABLE programs
    DROP CONSTRAINT programs_check,
    ADD CONSTRAINT programs_passcode_check
        CHECK ((kind <> 'fixer') = (passcode IS NOT NULL));
