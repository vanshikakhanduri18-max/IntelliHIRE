DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'fk_interview_sessions_candidate_id') THEN
        ALTER TABLE interview_sessions
            ADD CONSTRAINT fk_interview_sessions_candidate_id FOREIGN KEY (candidate_id) REFERENCES users (id);
    END IF;
END $$;
