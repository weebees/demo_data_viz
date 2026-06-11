-- Example benchmark query for duckdb_parquet.qmd
-- Adjust the Parquet path when running outside the demo folder.

SELECT
    region,
    smoker,
    COUNT(*) AS n,
    ROUND(AVG(charges), 2) AS avg_charges,
    ROUND(MEDIAN(charges), 2) AS median_charges
FROM read_parquet('data/marts/insurance.parquet')
GROUP BY region, smoker
ORDER BY region, smoker;
