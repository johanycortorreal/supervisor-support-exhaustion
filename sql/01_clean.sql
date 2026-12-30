-- 01_clean.sql | From the raw survey file to one tidy row per worker.
-- raw_gss holds every answer as text, the way it was delivered. Missing answers
-- are letter codes: '.i' = question did not apply, '.n' = no answer, '.d' = don't know,
-- '.s' = skipped on the web form, and so on. TRY_CAST turns any of them into NULL.

CREATE OR REPLACE TABLE typed AS
SELECT
    TRY_CAST(year     AS INTEGER) AS year,
    TRY_CAST(id       AS INTEGER) AS respondent_id,
    TRY_CAST(usedup   AS INTEGER) AS usedup,      -- 1 very often ... 5 never
    TRY_CAST(suphelp  AS INTEGER) AS suphelp,     -- 1 very true  ... 4 not at all true
    TRY_CAST(vstrat   AS INTEGER) AS stratum,     -- survey design
    TRY_CAST(vpsu     AS INTEGER) AS cluster_id,  -- survey design
    TRY_CAST(wtssnrps AS DOUBLE)  AS weight,
    usedup  AS usedup_raw,
    suphelp AS suphelp_raw
FROM raw_gss;

-- Every row gets exactly one status, so the cleaning can be counted and checked.
CREATE OR REPLACE TABLE labelled AS
SELECT *,
    CASE
        WHEN usedup_raw = '.i'                  THEN '1 not asked (not working, or not given this set of questions)'
        WHEN usedup NOT BETWEEN 1 AND 5
          OR usedup IS NULL                     THEN '2 no usable answer about exhaustion'
        WHEN weight IS NULL OR weight <= 0      THEN '3 extra AmeriSpeak sample (2022), not covered by the main weight'
        WHEN suphelp NOT BETWEEN 1 AND 4
          OR suphelp IS NULL                    THEN '4 no usable answer about the supervisor'
        ELSE                                         '5 kept'
    END AS row_status
FROM typed;

CREATE OR REPLACE TABLE workers AS
SELECT
    year, respondent_id, stratum, cluster_id, weight, suphelp,
    CASE WHEN usedup  <= 2 THEN 1 ELSE 0 END                         AS exhausted,
    CASE WHEN suphelp <= 2 THEN 'helpful' ELSE 'not helpful' END     AS supervisor
FROM labelled
WHERE row_status = '5 kept';
