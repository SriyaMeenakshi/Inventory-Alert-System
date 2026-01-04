-- 1. SETUP ENVIRONMENT
CREATE DATABASE IF NOT EXISTS AIFORGOOD_DB;
CREATE SCHEMA IF NOT EXISTS AIFORGOOD_DB.INVENTORY;
USE SCHEMA AIFORGOOD_DB.INVENTORY;

-- 2. CLEAN UP OLD OBJECTS (Fixes your error)
DROP VIEW IF EXISTS STOCK_HEALTH;
DROP DYNAMIC TABLE IF EXISTS STOCK_HEALTH;

-- 3. CREATE RAW DATA TABLE
CREATE OR REPLACE TABLE DAILY_STOCK (
    stock_date DATE,
    location STRING,
    item STRING,
    opening_stock INT,
    received INT,
    issued INT,
    closing_stock INT,
    lead_time_days INT
);

-- 4. INSERT INITIAL SEED DATA
INSERT INTO DAILY_STOCK VALUES
('2026-01-04', 'Central Hospital', 'Paracetamol (500mg)', 500, 0, 450, 50, 2),  -- CRITICAL
('2026-01-04', 'Central Hospital', 'Surgical Gloves', 1000, 200, 100, 1100, 3), -- SAFE
('2026-01-04', 'Rural Clinic A', 'Insulin Vials', 50, 0, 10, 40, 7),          -- LOW
('2026-01-04', 'Rural Clinic A', 'ORS Packets', 200, 0, 20, 180, 2),           -- SAFE
('2026-01-04', 'Disaster Camp 1', 'Rice (25kg Bags)', 20, 0, 18, 2, 3);        -- CRITICAL

-- 5. CREATE DYNAMIC TABLE (Now this will work!)
CREATE OR REPLACE DYNAMIC TABLE STOCK_HEALTH
 TARGET_LAG = '1 minute'
 WAREHOUSE = COMPUTE_WH
 AS
 SELECT
    location,
    item,
    closing_stock,
    AVG(issued) AS avg_daily_issue,
    ROUND(closing_stock / NULLIF(AVG(issued),0), 1) AS days_left,
    lead_time_days,
    CASE
        WHEN closing_stock / NULLIF(AVG(issued),0) < lead_time_days THEN 'CRITICAL'
        WHEN closing_stock / NULLIF(AVG(issued),0) < (lead_time_days + 3) THEN 'LOW'
        ELSE 'SAFE'
    END AS stock_status,
    GREATEST(ROUND((AVG(issued) * (lead_time_days + 3)) - closing_stock), 0) AS reorder_qty
 FROM DAILY_STOCK
 GROUP BY location, item, closing_stock, lead_time_days;

-- 6. CREATE A TASK (Simulates Live Data)
CREATE OR REPLACE TASK MOCK_DATA_GENERATOR
  WAREHOUSE = COMPUTE_WH
  SCHEDULE = '1 MINUTE'
AS
  INSERT INTO DAILY_STOCK 
  SELECT CURRENT_DATE, 'Rural Clinic A', 'Paracetamol (500mg)', 100, 10, UNIFORM(20, 40, RANDOM()), 50, 3;

-- 7. ACTIVATE EVERYTHING
ALTER DYNAMIC TABLE STOCK_HEALTH REFRESH; 
ALTER TASK MOCK_DATA_GENERATOR RESUME;
