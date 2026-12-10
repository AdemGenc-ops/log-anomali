-- Her blok için 29 olayın kaç kez geçtiğini say
CREATE MATERIALIZED VIEW block_features AS
SELECT
    b.block_id,
    b.label,
    COUNT(*) FILTER (WHERE e.event_id = 'E1')  AS e1,
    COUNT(*) FILTER (WHERE e.event_id = 'E2')  AS e2,
    COUNT(*) FILTER (WHERE e.event_id = 'E3')  AS e3,
    COUNT(*) FILTER (WHERE e.event_id = 'E4')  AS e4,
    COUNT(*) FILTER (WHERE e.event_id = 'E5')  AS e5,
    COUNT(*) FILTER (WHERE e.event_id = 'E6')  AS e6,
    COUNT(*) FILTER (WHERE e.event_id = 'E7')  AS e7,
    COUNT(*) FILTER (WHERE e.event_id = 'E8')  AS e8,
    COUNT(*) FILTER (WHERE e.event_id = 'E9')  AS e9,
    COUNT(*) FILTER (WHERE e.event_id = 'E10') AS e10,
    COUNT(*) FILTER (WHERE e.event_id = 'E11') AS e11,
    COUNT(*) FILTER (WHERE e.event_id = 'E12') AS e12,
    COUNT(*) FILTER (WHERE e.event_id = 'E13') AS e13,
    COUNT(*) FILTER (WHERE e.event_id = 'E14') AS e14,
    COUNT(*) FILTER (WHERE e.event_id = 'E15') AS e15,
    COUNT(*) FILTER (WHERE e.event_id = 'E16') AS e16,
    COUNT(*) FILTER (WHERE e.event_id = 'E17') AS e17,
    COUNT(*) FILTER (WHERE e.event_id = 'E18') AS e18,
    COUNT(*) FILTER (WHERE e.event_id = 'E19') AS e19,
    COUNT(*) FILTER (WHERE e.event_id = 'E20') AS e20,
    COUNT(*) FILTER (WHERE e.event_id = 'E21') AS e21,
    COUNT(*) FILTER (WHERE e.event_id = 'E22') AS e22,
    COUNT(*) FILTER (WHERE e.event_id = 'E23') AS e23,
    COUNT(*) FILTER (WHERE e.event_id = 'E24') AS e24,
    COUNT(*) FILTER (WHERE e.event_id = 'E25') AS e25,
    COUNT(*) FILTER (WHERE e.event_id = 'E26') AS e26,
    COUNT(*) FILTER (WHERE e.event_id = 'E27') AS e27,
    COUNT(*) FILTER (WHERE e.event_id = 'E28') AS e28,
    COUNT(*) FILTER (WHERE e.event_id = 'E29') AS e29
FROM blocks b
JOIN block_events e ON e.block_id = b.block_id
GROUP BY b.block_id, b.label;

-- Her blok bir kez geçtiği için benzersiz indeks
CREATE UNIQUE INDEX ON block_features (block_id);