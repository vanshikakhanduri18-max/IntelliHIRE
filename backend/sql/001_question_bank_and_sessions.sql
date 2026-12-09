CREATE TABLE IF NOT EXISTS companies (
    id   SERIAL       NOT NULL,
    name VARCHAR(120) NOT NULL,
    CONSTRAINT pk_companies PRIMARY KEY (id),
    CONSTRAINT uq_companies_name UNIQUE (name)
);

CREATE TABLE IF NOT EXISTS job_roles (
    id         SERIAL       NOT NULL,
    company_id INTEGER      NOT NULL,
    title      VARCHAR(120) NOT NULL,
    CONSTRAINT pk_job_roles PRIMARY KEY (id),
    CONSTRAINT uq_job_roles_company_id_title UNIQUE (company_id, title),
    CONSTRAINT fk_job_roles_company_id FOREIGN KEY (company_id) REFERENCES companies (id)
);

CREATE TABLE IF NOT EXISTS questions (
    id            SERIAL       NOT NULL,
    company_id    INTEGER      NOT NULL,
    role_id       INTEGER      NOT NULL,
    round         VARCHAR(32)  NOT NULL,
    difficulty    VARCHAR(32)  NOT NULL,
    topic         VARCHAR(120) NOT NULL,
    question_text TEXT         NOT NULL,
    source_url    VARCHAR(500),
    CONSTRAINT pk_questions PRIMARY KEY (id),
    CONSTRAINT fk_questions_company_id FOREIGN KEY (company_id) REFERENCES companies (id),
    CONSTRAINT fk_questions_role_id FOREIGN KEY (role_id) REFERENCES job_roles (id),
    CONSTRAINT ck_questions_interviewround
        CHECK (round IN ('HR', 'TECHNICAL', 'CODING', 'SYSTEM_DESIGN', 'BEHAVIORAL')),
    CONSTRAINT ck_questions_difficulty
        CHECK (difficulty IN ('EASY', 'MEDIUM', 'HARD'))
);

CREATE INDEX IF NOT EXISTS ix_questions_company_id_role_id_round_difficulty
    ON questions (company_id, role_id, round, difficulty);

CREATE TABLE IF NOT EXISTS interview_sessions (
    id               SERIAL      NOT NULL,
    candidate_id     INTEGER     NOT NULL,
    company_id       INTEGER     NOT NULL,
    role_id          INTEGER     NOT NULL,
    round            VARCHAR(32) NOT NULL,
    difficulty       VARCHAR(32) NOT NULL,
    duration_minutes INTEGER     NOT NULL,
    max_questions    INTEGER     NOT NULL,
    total_questions  INTEGER     NOT NULL,
    answered_count   INTEGER     NOT NULL,
    skipped_count    INTEGER     NOT NULL,
    status           VARCHAR(32) NOT NULL,
    created_at       TIMESTAMPTZ NOT NULL,
    started_at       TIMESTAMPTZ,
    expires_at       TIMESTAMPTZ,
    ended_at         TIMESTAMPTZ,
    CONSTRAINT pk_interview_sessions PRIMARY KEY (id),
    CONSTRAINT fk_interview_sessions_company_id FOREIGN KEY (company_id) REFERENCES companies (id),
    CONSTRAINT fk_interview_sessions_role_id FOREIGN KEY (role_id) REFERENCES job_roles (id),
    CONSTRAINT ck_interview_sessions_interviewround
        CHECK (round IN ('HR', 'TECHNICAL', 'CODING', 'SYSTEM_DESIGN', 'BEHAVIORAL')),
    CONSTRAINT ck_interview_sessions_difficulty
        CHECK (difficulty IN ('EASY', 'MEDIUM', 'HARD')),
    CONSTRAINT ck_interview_sessions_sessionstatus
        CHECK (status IN ('CREATED', 'IN_PROGRESS', 'COMPLETED', 'EXPIRED'))
);

CREATE INDEX IF NOT EXISTS ix_interview_sessions_candidate_id_created_at
    ON interview_sessions (candidate_id, created_at);

CREATE TABLE IF NOT EXISTS interview_session_questions (
    id          SERIAL      NOT NULL,
    session_id  INTEGER     NOT NULL,
    question_id INTEGER     NOT NULL,
    position    INTEGER     NOT NULL,
    status      VARCHAR(32) NOT NULL,
    answer_text TEXT,
    answered_at TIMESTAMPTZ,
    CONSTRAINT pk_interview_session_questions PRIMARY KEY (id),
    CONSTRAINT uq_interview_session_questions_session_id_position UNIQUE (session_id, position),
    CONSTRAINT uq_interview_session_questions_session_id_question_id UNIQUE (session_id, question_id),
    CONSTRAINT fk_interview_session_questions_session_id
        FOREIGN KEY (session_id) REFERENCES interview_sessions (id) ON DELETE CASCADE,
    CONSTRAINT fk_interview_session_questions_question_id
        FOREIGN KEY (question_id) REFERENCES questions (id),
    CONSTRAINT ck_interview_session_questions_questionstatus
        CHECK (status IN ('PENDING', 'ANSWERED', 'SKIPPED'))
);
