-- 02_checks.sql | Each check must return 0. run.py stops if one does not.
SELECT 'duplicate respondents' AS check_name,
       COUNT(*) - COUNT(DISTINCT (year, respondent_id)) AS problems FROM typed
UNION ALL
SELECT 'rows lost between raw and labelled',
       (SELECT COUNT(*) FROM raw_gss) - (SELECT COUNT(*) FROM labelled)
UNION ALL
SELECT 'kept rows with a missing value',
       COUNT(*) FILTER (WHERE weight IS NULL OR stratum IS NULL OR cluster_id IS NULL
                           OR suphelp IS NULL OR exhausted IS NULL) FROM workers;
