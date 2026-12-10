-- 1 Gerçek etiket ve tahmin karşılaştırması (SQL ile confusion matrix)
SELECT b.label AS gercek, p.predicted AS tahmin, COUNT(*) AS adet
FROM predictions p
JOIN blocks b ON b.block_id = p.block_id
WHERE p.run_id = 1
GROUP BY b.label, p.predicted
ORDER BY gercek, tahmin;

-- 2clea Modelin en şüphelendiği 5 blok
SELECT block_id, round(score::numeric, 3) AS anomali_olasiligi, predicted
FROM predictions
WHERE run_id = 1
ORDER BY score DESC
LIMIT 5;