-- 1. kısım: şablonlar ve bloklar
COPY event_templates (event_id, template)
FROM '/data/HDFS.log_templates.csv' WITH (FORMAT csv, HEADER true);

COPY blocks (block_id, label)
FROM '/data/anomaly_label.csv' WITH (FORMAT csv, HEADER true);