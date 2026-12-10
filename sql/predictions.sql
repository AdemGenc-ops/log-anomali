-- Her blok için modelin kararını belirten tablo
CREATE TABLE predictions (
    block_id    VARCHAR(30) NOT NULL REFERENCES blocks(block_id),
    run_id      INTEGER     NOT NULL REFERENCES model_runs(run_id),
    score       REAL,
    predicted   VARCHAR(10) NOT NULL CHECK (predicted IN ('Normal', 'Anomaly')),
    created_at  TIMESTAMP   DEFAULT now(),
    PRIMARY KEY (block_id, run_id)
);