
-- =====================================================
-- ZIPPTO NIGHT OWL ANALYTICS
-- 03 - UNIT ECONOMICS
-- Database: SQLite
-- Analysis period: 28 Sep 2026 - 22 Nov 2026
-- Timezone: IST
-- =====================================================

-- Business assumptions:
-- Gross margin = 22%
-- Packaging cost = Rs. 7 per order
-- Rider cost:
-- 00-03 = Rs. 58
-- 04-05 = Rs. 42
-- 06-21 = Rs. 34
-- 22-23 = Rs. 42
-- Night store cost = Rs. 2,300 per enabled store per night
-- Enabled night stores = 16
-- Total fixed night store cost = Rs. 36,800 per night

-- Analysis period filter:
-- substr(created_at_ist, 1, 10)
-- IST hour extraction:
-- CAST(substr(created_at_ist, 12, 2) AS INTEGER)


-- =====================================================
-- Q1. Revenue and variable costs by Day vs Night
-- =====================================================

WITH order_costs AS (
    SELECT
        order_id,
        substr(created_at_ist, 1, 10) AS order_date,
        CAST(substr(created_at_ist, 12, 2) AS INTEGER) AS order_hour,

        CASE
            WHEN CAST(substr(created_at_ist, 12, 2) AS INTEGER)
                 BETWEEN 0 AND 3
            THEN 'Night'
            ELSE 'Day'
        END AS time_period,

        gmv,
        discount,
        delivery_fee,

        (
            0.22 * (gmv - COALESCE(discount, 0))
            + COALESCE(delivery_fee, 0)
        ) AS net_revenue,

        CASE
            WHEN CAST(substr(created_at_ist, 12, 2) AS INTEGER)
                 BETWEEN 0 AND 3 THEN 58
            WHEN CAST(substr(created_at_ist, 12, 2) AS INTEGER)
                 BETWEEN 4 AND 5 THEN 42
            WHEN CAST(substr(created_at_ist, 12, 2) AS INTEGER)
                 BETWEEN 6 AND 21 THEN 34
            ELSE 42
        END AS rider_cost,

        7 AS packaging_cost

    FROM delivered_orders

    WHERE substr(created_at_ist, 1, 10)
          BETWEEN '2026-09-28' AND '2026-11-22'
)

SELECT
    time_period,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(SUM(net_revenue), 2) AS net_revenue,
    ROUND(SUM(rider_cost), 2) AS rider_cost,
    ROUND(SUM(packaging_cost), 2) AS packaging_cost,

    ROUND(
        SUM(net_revenue)
        - SUM(rider_cost)
        - SUM(packaging_cost),
        2
    ) AS contribution_before_store_cost,

    ROUND(
        (
            SUM(net_revenue)
            - SUM(rider_cost)
            - SUM(packaging_cost)
        ) / COUNT(DISTINCT order_id),
        2
    ) AS contribution_per_order

FROM order_costs
GROUP BY time_period
ORDER BY time_period;


-- =====================================================
-- Q2. Total Night Store Fixed Cost
-- =====================================================

SELECT
    CAST(
        julianday('2026-11-22') -
        julianday('2026-09-28') + 1
        AS INTEGER
    ) AS analysis_nights,

    16 AS enabled_night_stores,

    2300 AS cost_per_store_per_night,

    16 * 2300 AS total_store_cost_per_night,

    ROUND(
        (
            julianday('2026-11-22') -
            julianday('2026-09-28') + 1
        ) * 16 * 2300,
        2
    ) AS total_night_store_cost;


-- =====================================================
-- Q3. Daily Night Contribution After Store Costs
-- =====================================================

WITH RECURSIVE calendar(order_date) AS (

    SELECT '2026-09-28'

    UNION ALL

    SELECT date(order_date, '+1 day')
    FROM calendar
    WHERE order_date < '2026-11-22'
),

night_daily AS (
    SELECT
        substr(created_at_ist, 1, 10) AS order_date,

        COUNT(DISTINCT order_id) AS night_orders,

        SUM(
            0.22 * (gmv - COALESCE(discount, 0))
            + COALESCE(delivery_fee, 0)
        ) AS net_revenue,

        SUM(58) AS rider_cost,

        SUM(7) AS packaging_cost

    FROM delivered_orders

    WHERE substr(created_at_ist, 1, 10)
          BETWEEN '2026-09-28' AND '2026-11-22'

      AND CAST(substr(created_at_ist, 12, 2) AS INTEGER)
          BETWEEN 0 AND 3

    GROUP BY substr(created_at_ist, 1, 10)
)

SELECT
    c.order_date,

    COALESCE(n.night_orders, 0) AS night_orders,

    ROUND(COALESCE(n.net_revenue, 0), 2) AS net_revenue,

    ROUND(COALESCE(n.rider_cost, 0), 2) AS rider_cost,

    ROUND(COALESCE(n.packaging_cost, 0), 2) AS packaging_cost,

    16 * 2300 AS night_store_cost,

    ROUND(
        COALESCE(n.net_revenue, 0)
        - COALESCE(n.rider_cost, 0)
        - COALESCE(n.packaging_cost, 0)
        - (16 * 2300),
        2
    ) AS contribution_after_store_cost

FROM calendar c

LEFT JOIN night_daily n
    ON c.order_date = n.order_date

ORDER BY c.order_date;


-- =====================================================
-- Q4. City-Wise Night Contribution Before Store Costs
-- =====================================================

SELECT
    city,

    COUNT(DISTINCT order_id) AS night_orders,

    ROUND(
        SUM(
            0.22 * (gmv - COALESCE(discount, 0))
            + COALESCE(delivery_fee, 0)
        ),
        2
    ) AS net_revenue,

    ROUND(
        SUM(
            0.22 * (gmv - COALESCE(discount, 0))
            + COALESCE(delivery_fee, 0)
            - 58 - 7
        ),
        2
    ) AS contribution_before_store_cost,

    ROUND(
        SUM(
            0.22 * (gmv - COALESCE(discount, 0))
            + COALESCE(delivery_fee, 0)
            - 58 - 7
        ) / COUNT(DISTINCT order_id),
        2
    ) AS contribution_per_order

FROM delivered_orders

WHERE substr(created_at_ist, 1, 10)
      BETWEEN '2026-09-28' AND '2026-11-22'

  AND CAST(substr(created_at_ist, 12, 2) AS INTEGER)
      BETWEEN 0 AND 3

GROUP BY city

ORDER BY contribution_per_order DESC;


-- =====================================================
-- Q5. Overall Night Profitability After Fixed Costs
-- =====================================================

WITH night_summary AS (
    SELECT
        COUNT(DISTINCT order_id) AS night_orders,

        SUM(
            0.22 * (gmv - COALESCE(discount, 0))
            + COALESCE(delivery_fee, 0)
        ) AS net_revenue,

        SUM(58) AS rider_cost,

        SUM(7) AS packaging_cost

    FROM delivered_orders

    WHERE substr(created_at_ist, 1, 10)
          BETWEEN '2026-09-28' AND '2026-11-22'

      AND CAST(substr(created_at_ist, 12, 2) AS INTEGER)
          BETWEEN 0 AND 3
)

SELECT
    night_orders,

    ROUND(net_revenue, 2) AS net_revenue,

    ROUND(rider_cost, 2) AS rider_cost,

    ROUND(packaging_cost, 2) AS packaging_cost,

    2060800 AS total_store_cost,

    ROUND(
        net_revenue - rider_cost - packaging_cost,
        2
    ) AS contribution_before_store_cost,

    ROUND(
        net_revenue - rider_cost - packaging_cost - 2060800,
        2
    ) AS contribution_after_store_cost,

    ROUND(
        (
            net_revenue - rider_cost - packaging_cost - 2060800
        ) / night_orders,
        2
    ) AS contribution_per_order_after_store_cost

FROM night_summary;



-- =====================================================
-- END OF UNIT ECONOMICS
-- =====================================================
