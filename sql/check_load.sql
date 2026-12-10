-- Toplam olay satırıdır.
SELECT COUNT(*) AS toplam_olay FROM block_events;

-- Her blokta en az bir olay var mı? (575061 çıkmalı)
SELECT COUNT(DISTINCT block_id) AS olayi_olan_blok FROM block_events;

-- ilk 5 olay.
SELECT seq_no, event_id
FROM block_events
WHERE block_id = 'blk_-1608999687919862906'
ORDER BY seq_no
LIMIT 5;