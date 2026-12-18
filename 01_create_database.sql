-- =====================================================================
-- PhonePe Pulse Data Visualization - Step 1: create the database
-- =====================================================================

CREATE DATABASE IF NOT EXISTS phonepe_pulse;
USE phonepe_pulse;

-- ---------------------------------------------------------------------
-- DIMENSION TABLES (filled by 02_load_to_mysql.py)
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS dim_state;
CREATE TABLE dim_state (
    state_key     VARCHAR(80)  PRIMARY KEY,   -- normalised join key, e.g. 'andaman and nicobar islands'
    state_name    VARCHAR(80)  NOT NULL,      -- display name, e.g. 'Andaman and Nicobar Islands'
    region        VARCHAR(20)  NOT NULL,      -- North / South / East / West / Central / North East
    map_location  VARCHAR(100) NOT NULL       -- 'Karnataka, India' (helps the map find the right place)
);

DROP TABLE IF EXISTS dim_period;
CREATE TABLE dim_period (
    period_key    INT PRIMARY KEY,            -- 20231 = 2023 Q1
    year          INT NOT NULL,
    quarter       TINYINT NOT NULL,
    period_label  VARCHAR(10) NOT NULL,       -- '2023 Q1'
    period_index  INT NOT NULL                -- 1,2,3... in time order (used for QoQ)
);

DROP TABLE IF EXISTS dim_district;
CREATE TABLE dim_district (
    district_key  VARCHAR(160) PRIMARY KEY,   -- 'karnataka|bengaluru urban'
    state_key     VARCHAR(80)  NOT NULL,
    district      VARCHAR(100) NOT NULL
);

-- ---------------------------------------------------------------------
-- FACT TABLES (6 tables - matches the 6 CSV files in the dataset)
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS agg_transaction;
CREATE TABLE agg_transaction (
    state VARCHAR(80), state_key VARCHAR(80), year INT, quarter TINYINT, period_key INT,
    transaction_type VARCHAR(60), transaction_count BIGINT, transaction_amount DOUBLE
);

DROP TABLE IF EXISTS agg_user;
CREATE TABLE agg_user (
    state VARCHAR(80), state_key VARCHAR(80), year INT, quarter TINYINT, period_key INT,
    brand VARCHAR(60), user_count BIGINT, percentage DOUBLE
);

DROP TABLE IF EXISTS map_transaction;
CREATE TABLE map_transaction (
    state VARCHAR(80), state_key VARCHAR(80), year INT, quarter TINYINT, period_key INT,
    district VARCHAR(100), district_key VARCHAR(160), transaction_count BIGINT, transaction_amount DOUBLE
);

DROP TABLE IF EXISTS map_user;
CREATE TABLE map_user (
    state VARCHAR(80), state_key VARCHAR(80), year INT, quarter TINYINT, period_key INT,
    district VARCHAR(100), district_key VARCHAR(160), registered_users BIGINT
);

DROP TABLE IF EXISTS top_transaction;
CREATE TABLE top_transaction (
    state VARCHAR(80), state_key VARCHAR(80), year INT, quarter TINYINT, period_key INT,
    entity_type VARCHAR(10), entity_name VARCHAR(100), district_key VARCHAR(160), transaction_count BIGINT, transaction_amount DOUBLE
);

DROP TABLE IF EXISTS top_user;
CREATE TABLE top_user (
    state VARCHAR(80), state_key VARCHAR(80), year INT, quarter TINYINT, period_key INT,
    entity_type VARCHAR(10), entity_name VARCHAR(100), district_key VARCHAR(160), registered_users BIGINT
);

-- Indexes make Power BI refreshes and Workbench queries faster
CREATE INDEX ix_at ON agg_transaction (state_key, period_key);
CREATE INDEX ix_au ON agg_user       (state_key, period_key);
CREATE INDEX ix_mt ON map_transaction(state_key, period_key);
CREATE INDEX ix_mu ON map_user       (state_key, period_key);
CREATE INDEX ix_tt ON top_transaction(state_key, period_key);
CREATE INDEX ix_tu ON top_user       (state_key, period_key);

SHOW TABLES;
