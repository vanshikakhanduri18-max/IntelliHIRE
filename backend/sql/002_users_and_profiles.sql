CREATE TABLE IF NOT EXISTS users (
    id            SERIAL       NOT NULL,
    email         VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name     VARCHAR(120) NOT NULL,
    created_at    TIMESTAMPTZ  NOT NULL,
    CONSTRAINT pk_users PRIMARY KEY (id),
    CONSTRAINT uq_users_email UNIQUE (email)
);

CREATE TABLE IF NOT EXISTS candidate_profiles (
    id               SERIAL       NOT NULL,
    user_id          INTEGER      NOT NULL,
    phone            VARCHAR(20),
    college          VARCHAR(200),
    graduation_year  INTEGER,
    experience_years INTEGER      NOT NULL,
    target_role      VARCHAR(120),
    skills           TEXT,
    resume_url       VARCHAR(500),
    updated_at       TIMESTAMPTZ  NOT NULL,
    CONSTRAINT pk_candidate_profiles PRIMARY KEY (id),
    CONSTRAINT uq_candidate_profiles_user_id UNIQUE (user_id),
    CONSTRAINT fk_candidate_profiles_user_id FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);
