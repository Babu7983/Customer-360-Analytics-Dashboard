USE customer_360;
-- ==================================================
-- SECTION 1: DATABASE & TABLES
-- ==================================================

CREATE TABLE IF NOT EXISTS online_retail (
    InvoiceNo VARCHAR(20),
    StockCode VARCHAR(50),
    Description TEXT,
    Quantity INT,
    InvoiceDate DATETIME,
    UnitPrice DECIMAL(10,2),
    CustomerID INT,
    Country VARCHAR(100),
    Revenue DECIMAL(12,2),
    IsCancellation BOOLEAN,
    IsReturnOrNegative BOOLEAN
);

CREATE TABLE IF NOT EXISTS customer_rfm (
    CustomerID INT,
    LastPurchaseDate DATE,
    Frequency INT,
    Monetary DECIMAL(12,2),
    Recency INT,
    R_Score INT,
    F_Score INT,
    M_Score INT,
    RFM_Score VARCHAR(10),
    Segment VARCHAR(50)
);
SHOW TABLES;
DESCRIBE online_retail;
DESCRIBE customer_rfm;
-- ==================================================
-- SECTION 2: DATA VERIFICATION
-- ==================================================

SELECT COUNT(*) AS Total_Transactions
FROM online_retail;

SELECT COUNT(*) AS Total_Customers
FROM customer_rfm;

SELECT *
FROM customer_rfm
LIMIT 10;

-- ==================================================
-- SECTION 3: BUSINESS KPIs
-- ==================================================

-- 1. Total Customers
SELECT COUNT(DISTINCT CustomerID) AS Total_Customers
FROM online_retail;

-- 2. Total Orders
SELECT COUNT(DISTINCT InvoiceNo) AS Total_Orders
FROM online_retail;

-- 3. Total Revenue
SELECT ROUND(SUM(Revenue), 2) AS Total_Revenue
FROM online_retail;

-- 4. Average Order Value
SELECT ROUND(
    SUM(Revenue) / COUNT(DISTINCT InvoiceNo), 2
) AS Average_Order_Value
FROM online_retail;
-- ==================================================
-- SECTION 4: CUSTOMER SEGMENTATION
-- ==================================================

-- 1. Count Customers in Each Segment
SELECT
    Segment,
    COUNT(CustomerID) AS Total_Customers
FROM customer_rfm
GROUP BY Segment
ORDER BY Total_Customers DESC;


-- 2. Revenue by Customer Segment
SELECT
    Segment,
    ROUND(SUM(Monetary), 2) AS Total_Revenue
FROM customer_rfm
GROUP BY Segment
ORDER BY Total_Revenue DESC;


-- 3. Customer Segment Percentage
SELECT
    Segment,
    COUNT(CustomerID) AS Total_Customers,
    ROUND(
        COUNT(CustomerID) * 100.0 /
        (SELECT COUNT(*) FROM customer_rfm), 2
    ) AS Customer_Percentage
FROM customer_rfm
GROUP BY Segment
ORDER BY Customer_Percentage DESC;
-- ==================================================
-- SECTION 5: REPEAT CUSTOMER ANALYSIS
-- ==================================================

-- Repeat vs One-Time Customers
SELECT
    CASE
        WHEN Frequency > 1 THEN 'Repeat Customers'
        ELSE 'One-Time Customers'
    END AS Customer_Type,
    COUNT(CustomerID) AS Total_Customers
FROM customer_rfm
GROUP BY Customer_Type;

-- Repeat Customer Rate
SELECT
    ROUND(
        SUM(CASE WHEN Frequency > 1 THEN 1 ELSE 0 END)
        * 100.0 / COUNT(*), 2
    ) AS Repeat_Customer_Rate
FROM customer_rfm;

-- ==================================================
-- SECTION 6: AT-RISK CUSTOMER ANALYSIS
-- ==================================================

-- At-Risk Customer Count
SELECT
    Segment,
    COUNT(CustomerID) AS Total_Customers
FROM customer_rfm
WHERE Segment IN ('At Risk', 'Lost Customers', 'Needs Attention')
GROUP BY Segment;

-- At-Risk Customer Details
SELECT
    CustomerID,
    Recency,
    Frequency,
    Monetary,
    Segment
FROM customer_rfm
WHERE Segment IN ('At Risk', 'Lost Customers', 'Needs Attention')
ORDER BY Recency DESC;

-- Customers Inactive for 90+ Days
SELECT
    CustomerID,
    LastPurchaseDate,
    Recency,
    Monetary,
    Segment
FROM customer_rfm
WHERE Recency >= 90
ORDER BY Recency DESC;

-- ==================================================
-- SECTION 7: COUNTRY-WISE REVENUE & CUSTOMERS
-- ==================================================

-- Revenue by Country
SELECT
    Country,
    COUNT(DISTINCT InvoiceNo) AS Total_Orders,
    ROUND(SUM(Revenue), 2) AS Total_Revenue
FROM online_retail
GROUP BY Country
ORDER BY Total_Revenue DESC;

-- Customers by Country
SELECT
    Country,
    COUNT(DISTINCT CustomerID) AS Total_Customers
FROM online_retail
GROUP BY Country
ORDER BY Total_Customers DESC;
-- ==================================================
-- SECTION 8: TOP CUSTOMERS
-- ==================================================

-- Top 10 Customers by Revenue
SELECT
    CustomerID,
    ROUND(SUM(Monetary), 2) AS Total_Revenue,
    SUM(Frequency) AS Total_Orders
FROM customer_rfm
GROUP BY CustomerID
ORDER BY Total_Revenue DESC
LIMIT 10;

-- Top 10 Customers by Frequency
SELECT
    CustomerID,
    Frequency,
    Monetary,
    Segment
FROM customer_rfm
ORDER BY Frequency DESC
LIMIT 10;

-- High Value Customers
SELECT
    CustomerID,
    Frequency,
    Monetary,
    Recency,
    Segment
FROM customer_rfm
WHERE Monetary > (
    SELECT AVG(Monetary)
    FROM customer_rfm
)
ORDER BY Monetary DESC;

-- Loyal Customers
SELECT
    CustomerID,
    Frequency,
    Monetary,
    Recency,
    Segment
FROM customer_rfm
WHERE Segment = 'Loyal Customers'
ORDER BY Monetary DESC;

-- ==================================================
-- SECTION 9: MONTHLY REVENUE & PRODUCT PERFORMANCE
-- ==================================================

-- Monthly Revenue
SELECT
    YEAR(InvoiceDate) AS Year,
    MONTH(InvoiceDate) AS Month,
    ROUND(SUM(Revenue), 2) AS Monthly_Revenue
FROM online_retail
GROUP BY YEAR(InvoiceDate), MONTH(InvoiceDate)
ORDER BY Year, Month;

-- Top 10 Products by Revenue
SELECT
    StockCode,
    Description,
    SUM(Quantity) AS Total_Quantity_Sold,
    ROUND(SUM(Revenue), 2) AS Total_Revenue
FROM online_retail
GROUP BY StockCode, Description
ORDER BY Total_Revenue DESC
LIMIT 10;

-- Top 10 Products by Quantity
SELECT
    StockCode,
    Description,
    SUM(Quantity) AS Total_Quantity_Sold
FROM online_retail
GROUP BY StockCode, Description
ORDER BY Total_Quantity_Sold DESC
LIMIT 10;

-- ==================================================
-- SECTION 10: CUSTOMER PURCHASE BEHAVIOUR
-- ==================================================

-- Average Orders per Customer
SELECT
    ROUND(AVG(Frequency), 2) AS Average_Orders_Per_Customer
FROM customer_rfm;

-- Customers with Highest Recency
SELECT
    CustomerID,
    LastPurchaseDate,
    Recency,
    Frequency,
    Monetary,
    Segment
FROM customer_rfm
ORDER BY Recency DESC
LIMIT 20;

-- Average, Highest and Lowest Customer Value
SELECT
    ROUND(AVG(Monetary), 2) AS Average_Customer_Value,
    ROUND(MAX(Monetary), 2) AS Highest_Customer_Value,
    ROUND(MIN(Monetary), 2) AS Lowest_Customer_Value
FROM customer_rfm;

-- Segment-wise Average Spending
SELECT
    Segment,
    COUNT(CustomerID) AS Total_Customers,
    ROUND(AVG(Monetary), 2) AS Average_Spending
FROM customer_rfm
GROUP BY Segment
ORDER BY Average_Spending DESC;

-- ==================================================
-- SECTION 11: FINAL BUSINESS INSIGHTS
-- ==================================================

-- Revenue Contribution by Customer Segment
SELECT
    Segment,
    ROUND(SUM(Monetary), 2) AS Segment_Revenue,
    ROUND(
        SUM(Monetary) * 100.0 /
        (SELECT SUM(Monetary) FROM customer_rfm), 2
    ) AS Revenue_Percentage
FROM customer_rfm
GROUP BY Segment
ORDER BY Segment_Revenue DESC;

-- Overall Customer Business Summary
SELECT
    COUNT(*) AS Total_Customers,
    SUM(CASE WHEN Frequency > 1 THEN 1 ELSE 0 END) AS Repeat_Customers,
    SUM(CASE WHEN Recency >= 90 THEN 1 ELSE 0 END) AS Inactive_90_Days,
    ROUND(SUM(Monetary), 2) AS Total_Customer_Revenue,
    ROUND(AVG(Monetary), 2) AS Average_Customer_Value
FROM customer_rfm;

