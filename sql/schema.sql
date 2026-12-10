-- Olay şablonları: E1, E2, ... ve metinleri
CREATE TABLE event_templates (
    event_id  VARCHAR(5)  PRIMARY KEY,
    template  TEXT        NOT NULL
);

-- Bloklar ve gerçek etiketleri
CREATE TABLE blocks (
    block_id  VARCHAR(30) PRIMARY KEY,
    label     VARCHAR(10) NOT NULL CHECK (label IN ('Normal', 'Anomaly'))
);

-- Hangi blokta hangi olay kaçıncı sırada geçmiş
CREATE TABLE block_events (
    block_id  VARCHAR(30) NOT NULL REFERENCES blocks(block_id),
    seq_no    INTEGER     NOT NULL,
    event_id  VARCHAR(5)  NOT NULL REFERENCES event_templates(event_id),
    PRIMARY KEY (block_id, seq_no)
);