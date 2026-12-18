-- =====================================================================
-- PhonePe Pulse - Step 3: check the load and explore in MySQL Workbench
-- Run one query at a time: put the cursor in it and press Ctrl + Enter
-- =====================================================================
USE phonepe_pulse;

-- ---------------------------------------------------------------------
-- A. DATA CHECKS (do these before opening Power BI)
-- ---------------------------------------------------------------------

-- A1. Row count of every table
SELECT 'agg_transaction' AS table_name, COUNT(*) AS row_count FROM agg_transaction
UNION ALL SELECT 'agg_user',       COUNT(*) FROM agg_user
UNION ALL SELECT 'map_transaction',COUNT(*) FROM map_transaction
UNION ALL SELECT 'map_user',       COUNT(*) FROM map_user
UNION ALL SELECT 'top_transaction',COUNT(*) FROM top_transaction
UNION ALL SELECT 'top_user',       COUNT(*) FROM top_user
UNION ALL SELECT 'dim_state',      COUNT(*) FROM dim_state
UNION ALL SELECT 'dim_period',     COUNT(*) FROM dim_period
UNION ALL SELECT 'dim_district',   COUNT(*) FROM dim_district;

-- A2. Which years and quarters do we have? (look for missing quarters)
SELECT year, GROUP_CONCAT(DISTINCT quarter ORDER BY quarter) AS quarters
FROM agg_transaction GROUP BY year ORDER BY year;

-- A3. State names that do not match dim_state (should return 0 rows)
SELECT DISTINCT f.state
FROM agg_transaction f LEFT JOIN dim_state d ON d.state_key = f.state_key
WHERE d.state_key IS NULL;

-- A4. Negative or empty values (should return 0 rows)
SELECT * FROM agg_transaction WHERE transaction_amount < 0 OR transaction_count < 0;

-- A5. Duplicate rows (should return 0 rows)
SELECT state, year, quarter, transaction_type, COUNT(*) AS copies
FROM agg_transaction GROUP BY state, year, quarter, transaction_type HAVING COUNT(*) > 1;

-- A6. Cross-check: district totals vs state totals (should be close)
SELECT a.state, a.state_amt, m.district_amt,
       ROUND(100 * (m.district_amt - a.state_amt) / a.state_amt, 2) AS diff_pct
FROM (SELECT state, SUM(transaction_amount) state_amt FROM agg_transaction GROUP BY state) a
JOIN (SELECT state, SUM(transaction_amount) district_amt FROM map_transaction GROUP BY state) m
  ON m.state = a.state
ORDER BY ABS(diff_pct) DESC;

-- ---------------------------------------------------------------------
-- B. ANALYSIS QUERIES (use the answers in your insights page)
-- ---------------------------------------------------------------------

-- B1. Top 10 states by transaction amount (Rs crore)
SELECT state, ROUND(SUM(transaction_amount) / 1e7, 2) AS amount_cr, SUM(transaction_count) AS txn_count
FROM agg_transaction GROUP BY state ORDER BY amount_cr DESC LIMIT 10;

-- B2. Bottom 10 states by transaction amount
SELECT state, ROUND(SUM(transaction_amount) / 1e7, 2) AS amount_cr
FROM agg_transaction GROUP BY state ORDER BY amount_cr ASC LIMIT 10;

-- B3. Share of each payment type
SELECT transaction_type,
       ROUND(100 * SUM(transaction_amount) / (SELECT SUM(transaction_amount) FROM agg_transaction), 2) AS amount_share_pct,
       ROUND(100 * SUM(transaction_count)  / (SELECT SUM(transaction_count)  FROM agg_transaction), 2) AS count_share_pct
FROM agg_transaction GROUP BY transaction_type ORDER BY amount_share_pct DESC;

-- B4. Year-on-year growth for all India
WITH y AS (
  SELECT year, SUM(transaction_amount) amt, SUM(transaction_count) cnt
  FROM agg_transaction GROUP BY year
)
SELECT year, ROUND(amt / 1e7, 2) AS amount_cr, cnt,
       ROUND(100 * (amt / LAG(amt) OVER (ORDER BY year) - 1), 2) AS yoy_amount_pct,
       ROUND(100 * (cnt / LAG(cnt) OVER (ORDER BY year) - 1), 2) AS yoy_count_pct
FROM y ORDER BY year;

-- B5. Quarter-on-quarter growth
WITH q AS (
  SELECT period_key, year, quarter, SUM(transaction_amount) amt
  FROM agg_transaction GROUP BY period_key, year, quarter
)
SELECT CONCAT(year, ' Q', quarter) AS period, ROUND(amt / 1e7, 2) AS amount_cr,
       ROUND(100 * (amt / LAG(amt) OVER (ORDER BY period_key) - 1), 2) AS qoq_pct
FROM q ORDER BY period_key;

-- B6. CAGR by state between first and last FULL year
--     (2018 and 2022 are the first and last complete years in this dataset - see query A2)
SET @y1 = 2018, @y2 = 2022;
SELECT state,
       ROUND(SUM(CASE WHEN year = @y1 THEN transaction_amount END) / 1e7, 2) AS start_cr,
       ROUND(SUM(CASE WHEN year = @y2 THEN transaction_amount END) / 1e7, 2) AS end_cr,
       ROUND(100 * (POW(SUM(CASE WHEN year = @y2 THEN transaction_amount END)
                      / SUM(CASE WHEN year = @y1 THEN transaction_amount END), 1 / (@y2 - @y1)) - 1), 2) AS cagr_pct
FROM agg_transaction GROUP BY state ORDER BY cagr_pct DESC;

-- B7. Average transaction value by state (Rs per transaction)
SELECT state, ROUND(SUM(transaction_amount) / SUM(transaction_count), 2) AS avg_txn_value
FROM agg_transaction GROUP BY state ORDER BY avg_txn_value DESC;

-- B8. Top 10 districts by amount
SELECT state, district, ROUND(SUM(transaction_amount) / 1e7, 2) AS amount_cr
FROM map_transaction GROUP BY state, district ORDER BY amount_cr DESC LIMIT 10;

-- B9. Top 10 districts by registered users in the latest quarter
SELECT state, entity_name AS district, registered_users
FROM top_user
WHERE period_key = (SELECT MAX(period_key) FROM top_user)
ORDER BY registered_users DESC LIMIT 10;

-- B10. Registered users and transactions per user in the latest quarter
SELECT u.state, u.registered_users, t.txn_count,
       ROUND(t.txn_count / u.registered_users, 1) AS txn_per_user
FROM (SELECT state, SUM(registered_users) AS registered_users FROM map_user
      WHERE period_key = (SELECT MAX(period_key) FROM map_user) GROUP BY state) u
JOIN (SELECT state, SUM(transaction_count) AS txn_count FROM agg_transaction
      WHERE period_key = (SELECT MAX(period_key) FROM agg_transaction) GROUP BY state) t
  ON t.state = u.state
ORDER BY u.registered_users DESC;

-- B11. Mobile brand share (all India)
SELECT brand, SUM(user_count) AS users,
       ROUND(100 * SUM(user_count) / (SELECT SUM(user_count) FROM agg_user), 2) AS share_pct
FROM agg_user GROUP BY brand ORDER BY users DESC;

-- B12. Region summary
SELECT d.region, ROUND(SUM(f.transaction_amount) / 1e7, 2) AS amount_cr,
       ROUND(100 * SUM(f.transaction_amount) / (SELECT SUM(transaction_amount) FROM agg_transaction), 2) AS share_pct
FROM agg_transaction f JOIN dim_state d ON d.state_key = f.state_key
GROUP BY d.region ORDER BY amount_cr DESC;
