-- 03_answer.sql | Weighted share of workers who felt used up often or very often.
SELECT
    year,
    supervisor,
    COUNT(*)                                                       AS people,
    ROUND(100 * SUM(weight * exhausted) / SUM(weight), 1)          AS pct_exhausted
FROM workers
GROUP BY year, supervisor
ORDER BY year, supervisor;
