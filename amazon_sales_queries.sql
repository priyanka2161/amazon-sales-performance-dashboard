-- =====================================================================
-- AMAZON SALES PERFORMANCE ANALYSIS - SQL QUERIES
-- Target Dataset: Cleaned Amazon Sale Report (amazon_sales_cleaned.csv)
-- Dialect: Standard SQL (Compatible with MySQL, PostgreSQL, and SQL Server)
-- =====================================================================

-- NOTE ON HYPHENATED COLUMN NAMES:
-- If your SQL database encounters errors with column names like 'Order ID' or 'ship-city',
-- you must enclose them in identifiers:
--   - MySQL / MariaDB: Use backticks (e.g., `Order ID`, `ship-city`)
--   - PostgreSQL / SQLite: Use double quotes (e.g., "Order ID", "ship-city")
--   - SQL Server (T-SQL): Use square brackets (e.g., [Order ID], [ship-city])

-- For maximum compatibility, standard double quotes (PostgreSQL standard) are used below.

-- ---------------------------------------------------------------------
-- 1. DATABASE SCHEMA SETUP (TABLE CREATION)
-- ---------------------------------------------------------------------
-- Run this statement to create a table in your SQL database before importing the cleaned CSV.

CREATE TABLE amazon_sales (
    "Order ID" VARCHAR(50),
    "Date" DATE,
    "Status" VARCHAR(50),
    "Fulfilment" VARCHAR(50),
    "ship-service-level" VARCHAR(50),
    "Style" VARCHAR(50),
    "SKU" VARCHAR(100),
    "Category" VARCHAR(50),
    "Size" VARCHAR(20),
    "ASIN" VARCHAR(20),
    "Courier Status" VARCHAR(50),
    "Qty" INT,
    "currency" VARCHAR(10),
    "Amount" DECIMAL(10, 2),
    "ship-city" VARCHAR(100),
    "ship-state" VARCHAR(100),
    "ship-postal-code" VARCHAR(20),
    "promotion-ids" TEXT,
    "B2B" BOOLEAN
);


-- ---------------------------------------------------------------------
-- 2. KEY PERFORMANCE INDICATORS (KPIs)
-- ---------------------------------------------------------------------

-- Query 2.1: High-Level Business Metrics
-- Calculates the main performance statistics for the store.
SELECT 
    SUM("Amount") AS "Total Revenue (INR)",
    COUNT(DISTINCT "Order ID") AS "Total Orders",
    SUM("Qty") AS "Total Quantity Sold",
    SUM("Amount") / COUNT(DISTINCT "Order ID") AS "Average Order Value (AOV)",
    SUM(CASE WHEN "Status" LIKE '%Cancelled%' THEN 1 ELSE 0 END) * 100.0 / COUNT(DISTINCT "Order ID") AS "Cancellation Rate (%)"
FROM 
    amazon_sales;


-- ---------------------------------------------------------------------
-- 3. SALES AND CATEGORY PERFORMANCE
-- ---------------------------------------------------------------------

-- Query 3.1: Product Category Breakdown
-- Identifies which product lines generate the most revenue and volume.
SELECT 
    "Category",
    SUM("Qty") AS "Total Units Sold",
    SUM("Amount") AS "Total Revenue",
    ROUND(SUM("Amount") * 100.0 / SUM(SUM("Amount")) OVER(), 2) AS "Revenue Contribution (%)"
FROM 
    amazon_sales
GROUP BY 
    "Category"
ORDER BY 
    "Total Revenue" DESC;


-- Query 3.2: Top-Selling Sizes within Categories
-- Identifies the fastest-moving size configurations to optimize inventory.
SELECT 
    "Category",
    "Size",
    SUM("Qty") AS "Units Sold"
FROM 
    amazon_sales
GROUP BY 
    "Category", 
    "Size"
ORDER BY 
    "Category" ASC, 
    "Units Sold" DESC;


-- ---------------------------------------------------------------------
-- 4. LOGISTICS & FULFILLMENT EFFICIENCY
-- ---------------------------------------------------------------------

-- Query 4.1: Fulfillment Performance
-- Compares Merchant-fulfilled (FBM) vs. Amazon-fulfilled (FBA) sales and averages.
SELECT 
    "Fulfilment",
    COUNT(DISTINCT "Order ID") AS "Total Orders",
    SUM("Amount") AS "Total Revenue",
    AVG("Amount") AS "Average Order Value"
FROM 
    amazon_sales
GROUP BY 
    "Fulfilment"
ORDER BY 
    "Total Revenue" DESC;


-- Query 4.2: Shipping Service Tiers and Order Cancellations
-- Tracks whether expedited service level leads to higher fulfillment rates.
SELECT 
    "ship-service-level",
    COUNT(DISTINCT "Order ID") AS "Total Orders",
    SUM(CASE WHEN "Status" LIKE '%Cancelled%' THEN 1 ELSE 0 END) AS "Cancelled Orders",
    ROUND(SUM(CASE WHEN "Status" LIKE '%Cancelled%' THEN 1 ELSE 0 END) * 100.0 / COUNT(DISTINCT "Order ID"), 2) AS "Cancellation Rate (%)"
FROM 
    amazon_sales
GROUP BY 
    "ship-service-level";


-- ---------------------------------------------------------------------
-- 5. GEOGRAPHICAL PERFORMANCE
-- ---------------------------------------------------------------------

-- Query 5.1: Top 10 Indian States by Sales
-- Focuses marketing campaigns on high-performing geographical clusters.
SELECT 
    "ship-state" AS "State",
    COUNT(DISTINCT "Order ID") AS "Order Count",
    SUM("Amount") AS "Total Revenue",
    ROUND(SUM("Amount") * 100.0 / SUM(SUM("Amount")) OVER(), 2) AS "National Sales Share (%)"
FROM 
    amazon_sales
GROUP BY 
    "ship-state"
ORDER BY 
    "Total Revenue" DESC
LIMIT 10;


-- Query 5.2: Top Cities in the Highest Performing State (Maharashtra)
-- Drill-down query to identify hot-spot shipping cities.
SELECT 
    "ship-city" AS "City",
    COUNT(DISTINCT "Order ID") AS "Orders",
    SUM("Amount") AS "Total Sales"
FROM 
    amazon_sales
WHERE 
    "ship-state" = 'Maharashtra'
GROUP BY 
    "ship-city"
ORDER BY 
    "Total Sales" DESC
LIMIT 5;


-- ---------------------------------------------------------------------
-- 6. BUSINESS SEGMENT ANALYSIS (B2B vs B2C)
-- ---------------------------------------------------------------------

-- Query 6.1: Corporate (B2B) vs Consumer (B2C) Analysis
-- Checks if corporate clients represent a viable growth engine with larger cart sizes.
SELECT 
    CASE WHEN "B2B" = TRUE THEN 'B2B (Corporate)' ELSE 'B2C (Consumer)' END AS "Customer Segment",
    COUNT(DISTINCT "Order ID") AS "Total Orders",
    SUM("Amount") AS "Total Revenue",
    SUM("Qty") AS "Total Units Sold",
    SUM("Amount") / COUNT(DISTINCT "Order ID") AS "Average Ticket Size"
FROM 
    amazon_sales
GROUP BY 
    "B2B";


-- ---------------------------------------------------------------------
-- 7. TEMPORAL & TREND ANALYSIS
-- ---------------------------------------------------------------------

-- Query 7.1: Month-over-Month (MoM) Sales Growth
-- Tracks monthly growth percentages.
WITH MonthlySales AS (
    SELECT 
        -- Extract Year-Month representation (Works in PostgreSQL/MySQL)
        DATE_TRUNC('month', "Date") AS "Month",
        SUM("Amount") AS "Revenue"
    FROM 
        amazon_sales
    GROUP BY 
        DATE_TRUNC('month', "Date")
)
SELECT 
    "Month",
    "Revenue",
    LAG("Revenue") OVER (ORDER BY "Month") AS "Previous Month Revenue",
    ROUND((("Revenue" - LAG("Revenue") OVER (ORDER BY "Month")) * 100.0 / LAG("Revenue") OVER (ORDER BY "Month")), 2) AS "MoM Growth (%)"
FROM 
    MonthlySales
ORDER BY 
    "Month";
