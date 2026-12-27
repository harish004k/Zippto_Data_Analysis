
-- =====================================================
-- ZIPPTO NIGHT OWL ANALYTICS
-- 01 - DATA QUALITY CHECKS
-- Database: SQLite
-- =====================================================


-- 1. Total delivered records

SELECT
    COUNT(*) AS total_records
FROM delivered_orders;


-- 2. Check duplicate order IDs

SELECT
    order_id,
    COUNT(*) AS duplicate_count
FROM delivered_orders
GROUP BY order_id
HAVING COUNT(*) > 1
ORDER BY duplicate_count DESC;


-- 3. Check missing important values

SELECT
    SUM(CASE WHEN order_id IS NULL THEN 1 ELSE 0 END)
        AS missing_order_id,

    SUM(CASE WHEN customer_id IS NULL THEN 1 ELSE 0 END)
        AS missing_customer_id,

    SUM(CASE WHEN city IS NULL THEN 1 ELSE 0 END)
        AS missing_city,

    SUM(CASE WHEN created_at_ist IS NULL THEN 1 ELSE 0 END)
        AS missing_created_at,

    SUM(CASE WHEN gmv IS NULL THEN 1 ELSE 0 END)
        AS missing_gmv

FROM delivered_orders;


-- 4. City distribution

SELECT
    city,
    COUNT(DISTINCT order_id) AS total_orders
FROM delivered_orders
GROUP BY city
ORDER BY total_orders DESC;


-- 5. Order status distribution

SELECT
    status,
    COUNT(*) AS total_records
FROM delivered_orders
GROUP BY status
ORDER BY total_records DESC;


-- 6. Check test records

SELECT
    is_test,
    COUNT(*) AS total_records
FROM delivered_orders
GROUP BY is_test;


-- 7. Check date range

SELECT
    MIN(created_at_ist) AS first_order_date,
    MAX(created_at_ist) AS last_order_date
FROM delivered_orders;


-- 8. Check negative GMV values

SELECT
    COUNT(*) AS negative_gmv_records
FROM delivered_orders
WHERE gmv < 0;


-- 9. Check negative discounts

SELECT
    COUNT(*) AS negative_discount_records
FROM delivered_orders
WHERE discount < 0;


-- 10. Check missing delivery time

SELECT
    COUNT(*) AS missing_delivery_time
FROM delivered_orders
WHERE delivered_minutes IS NULL;


-- =====================================================
-- END OF DATA QUALITY CHECKS
-- =====================================================
