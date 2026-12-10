--  Ara tablo: dosyayı olduğu gibi alır.
CREATE TABLE raw_traces (
    block_id      VARCHAR(30),
    label         TEXT,
    type          TEXT,
    features      TEXT,
    time_interval TEXT,
    latency       TEXT
);

COPY raw_traces FROM '/data/Event_traces.csv' WITH (FORMAT csv, HEADER true);
--  Listeyi parçalar, her olayı ayrı satır yapar.
INSERT INTO block_events (block_id, seq_no, event_id)
SELECT r.block_id, t.sira, t.olay
FROM raw_traces r
CROSS JOIN LATERAL unnest(
    string_to_array(trim(both '[]' from r.features), ',')
) WITH ORDINALITY AS t(olay, sira);