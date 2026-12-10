-- Deney için aynı 29 özelliği tek bir JSONB doküman olarak saklanmaktır.


DROP TABLE IF EXISTS block_features_json;

CREATE TABLE block_features_json AS
SELECT block_id,
       label,
       to_jsonb(f) - 'block_id' - 'label' AS features
FROM block_features f;

ALTER TABLE block_features_json ADD PRIMARY KEY (block_id);