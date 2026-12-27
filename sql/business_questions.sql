
-- =====================================================
-- ZIPPTO NIGHT OWL ANALYTICS
-- BUSINESS QUESTIONS - CORRECTED
-- Analysis period: 28 Sep 2026 to 22 Nov 2026
-- Timezone: Asia/Kolkata (IST)
-- =====================================================

-- Q1. Total delivered orders since launch

SELECT COUNT(DISTINCT order_id) AS total_orders
FROM delivered_orders
WHERE substr(created_at_ist, 1, 10)
      BETWEEN '2026-09-28' AND '2026-11-22';


-- Q2. Day vs Night order distribution

SELECT
    CASE
        WHEN CAST(substr(created_at_ist, 12, 2) AS INTEGER)
             BETWEEN 0 AND 3
        THEN 'Night'
        ELSE 'Day'
    END AS time_period,
    COUNT(DISTINCT order_id) AS total_orders

FROM delivered_orders

WHERE substr(created_at_ist, 1, 10)
      BETWEEN '2026-09-28' AND '2026-11-22'

GROUP BY time_period;


-- Q3. Night order percentage

SELECT
    ROUND(
        100.0 * SUM(
            CASE
                WHEN CAST(substr(created_at_ist, 12, 2) AS INTEGER)
                     BETWEEN 0 AND 3
                THEN 1 ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS night_order_percentage

FROM delivered_orders

WHERE substr(created_at_ist, 1, 10)
      BETWEEN '2026-09-28' AND '2026-11-22';


-- Q4. City-wise net GMV

SELECT
    city,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(
        SUM(gmv - COALESCE(discount, 0)), 2
    ) AS net_gmv

FROM delivered_orders

WHERE substr(created_at_ist, 1, 10)
      BETWEEN '2026-09-28' AND '2026-11-22'

GROUP BY city
ORDER BY net_gmv DESC;


-- Q5. Day vs Night Average Order Value

SELECT
    CASE
        WHEN CAST(substr(created_at_ist, 12, 2) AS INTEGER)
             BETWEEN 0 AND 3
        THEN 'Night'
        ELSE 'Day'
    END AS time_period,

    ROUND(
        SUM(gmv) * 1.0 / COUNT(DISTINCT order_id),
        2
    ) AS average_order_value

FROM delivered_orders

WHERE substr(created_at_ist, 1, 10)
      BETWEEN '2026-09-28' AND '2026-11-22'

GROUP BY time_period;


-- Q6. Day vs Night on-time delivery percentage

SELECT
    CASE
        WHEN CAST(substr(created_at_ist, 12, 2) AS INTEGER)
             BETWEEN 0 AND 3
        THEN 'Night'
        ELSE 'Day'
    END AS time_period,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN delivered_minutes <= promised_minutes
                THEN 1 ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS on_time_percentage

FROM delivered_orders

WHERE substr(created_at_ist, 1, 10)
      BETWEEN '2026-09-28' AND '2026-11-22'
  AND delivered_minutes IS NOT NULL
  AND promised_minutes IS NOT NULL

GROUP BY time_period;


-- Q7. Night orders by city

SELECT
    city,
    COUNT(DISTINCT order_id) AS night_orders

FROM delivered_orders

WHERE substr(created_at_ist, 1, 10)
      BETWEEN '2026-09-28' AND '2026-11-22'
  AND CAST(substr(created_at_ist, 12, 2) AS INTEGER)
      BETWEEN 0 AND 3

GROUP BY city
ORDER BY night_orders DESC;


-- Q8. Night repeat customer rate

WITH night_customers AS (

    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS order_count

    FROM delivered_orders

    WHERE substr(created_at_ist, 1, 10)
          BETWEEN '2026-09-28' AND '2026-11-22'
      AND CAST(substr(created_at_ist, 12, 2) AS INTEGER)
          BETWEEN 0 AND 3

    GROUP BY customer_id
)

SELECT
    COUNT(CASE WHEN order_count >= 2 THEN 1 END)
        AS repeat_customers,

    COUNT(*) AS total_night_customers,

    ROUND(
        100.0 * COUNT(
            CASE WHEN order_count >= 2 THEN 1 END
        ) / COUNT(*),
        2
    ) AS night_repeat_rate

FROM night_customers;


-- =====================================================
-- END
-- =====================================================
