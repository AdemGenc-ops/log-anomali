--Her model eğitiminin sonucu burada saklanır
CREATE TABLE model_runs (
    run_id          SERIAL PRIMARY KEY,
    model_name      VARCHAR(50) NOT NULL,
    params          JSONB,
    accuracy_score  REAL,
    precision_score REAL,
    recall_score    REAL,
    f1_score        REAL,
    train_seconds   REAL,
    n_train         INTEGER,
    n_test          INTEGER,
    created_at      TIMESTAMP DEFAULT now()
);