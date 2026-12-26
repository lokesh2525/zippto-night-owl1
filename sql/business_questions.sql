-- Q1: Total delivered orders after cleaning (full dataset)

SELECT
    COUNT(DISTINCT order_id) AS total_delivered_orders
FROM orders_clean
WHERE status = 'DELIVERED'
  AND COALESCE(is_test, FALSE) = FALSE;

-- Q2: Net GMV by city since launch (GMV - refunds)

WITH delivered AS (
    SELECT
        order_id,
        city,
        gmv
    FROM orders_clean
    WHERE status = 'DELIVERED'
      AND created_at >= '2026-09-28'
),
refunds_by_order AS (
    SELECT
        order_id_original AS order_id,
        SUM(ABS(gmv)) AS refunded_gmv
    FROM refunds_clean
    GROUP BY order_id_original
)
SELECT
    d.city,
    ROUND(
        SUM(d.gmv - COALESCE(r.refunded_gmv, 0)),
        2
    ) AS net_gmv
FROM delivered d
LEFT JOIN refunds_by_order r
    ON d.order_id = r.order_id
GROUP BY d.city
ORDER BY net_gmv DESC;

-- Q3: Share of night orders

SELECT
    COUNT(*) AS total_orders,
    SUM(
        CASE WHEN EXTRACT(HOUR FROM created_at) < 4
        THEN 1 ELSE 0 END
    ) AS night_orders,
    ROUND(
        100.0 * SUM(
            CASE WHEN EXTRACT(HOUR FROM created_at) < 4
            THEN 1 ELSE 0 END
        ) / COUNT(*),
        2
    ) AS night_order_share_pct
FROM orders_clean
WHERE status = 'DELIVERED'
  AND created_at >= '2026-09-28';

-- Q4: Night vs Day AOV

SELECT
    CASE
        WHEN EXTRACT(HOUR FROM created_at) < 4
        THEN 'Night'
        ELSE 'Day'
    END AS time_band,

    COUNT(DISTINCT order_id) AS total_orders,

    ROUND(SUM(gmv), 2) AS total_gmv,

    ROUND(
        SUM(gmv) / COUNT(DISTINCT order_id),
        2
    ) AS AOV

FROM orders_clean

WHERE status = 'DELIVERED'
  AND created_at >= '2026-09-28'

GROUP BY time_band
ORDER BY time_band;

-- Q5: On-time delivery percentage by Night vs Day

SELECT
    CASE
        WHEN EXTRACT(HOUR FROM created_at) < 4
        THEN 'Night'
        ELSE 'Day'
    END AS time_band,

    COUNT(*) AS total_orders,

    SUM(
        CASE
            WHEN delivered_minutes <= promised_minutes
            THEN 1 ELSE 0
        END
    ) AS on_time_orders,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN delivered_minutes <= promised_minutes
                THEN 1 ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS on_time_percentage

FROM orders_clean

WHERE status = 'DELIVERED'
  AND created_at >= '2026-09-28'

GROUP BY time_band
ORDER BY time_band;


-- Q6: Cancellation rate by Night vs Day

SELECT
    CASE
        WHEN EXTRACT(HOUR FROM created_at) < 4
        THEN 'Night'
        ELSE 'Day'
    END AS time_band,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN status = 'CANCELLED' THEN 1 ELSE 0 END)
        AS cancelled_orders,
    ROUND(
        100.0 * SUM(CASE WHEN status = 'CANCELLED' THEN 1 ELSE 0 END)
        / COUNT(*), 2
    ) AS cancellation_percentage
FROM orders_clean
WHERE created_at >= '2026-09-28'
GROUP BY time_band
ORDER BY time_band;

-- Q7: Repeat night customer rate

WITH night_customers AS (
    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS night_orders
    FROM orders_clean
    WHERE status = 'DELIVERED'
      AND created_at >= '2026-09-28'
      AND EXTRACT(HOUR FROM created_at) < 4
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS total_night_customers,
    SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END)
        AS repeat_night_customers,
    ROUND(
        100.0 * SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END)
        / COUNT(*), 2
    ) AS repeat_customer_percentage
FROM night_customers;

-- Q8: Refund rate by Night vs Day

WITH delivered AS (
    SELECT
        order_id,
        CASE
            WHEN EXTRACT(HOUR FROM created_at) < 4
            THEN 'Night'
            ELSE 'Day'
        END AS time_band,
        gmv
    FROM orders_clean
    WHERE status = 'DELIVERED'
      AND created_at >= '2026-09-28'
),
refunds AS (
    SELECT
        order_id_original AS order_id,
        ABS(gmv) AS refund_amount
    FROM refunds_clean
)
SELECT
    d.time_band,
    COUNT(DISTINCT d.order_id) AS delivered_orders,
    COUNT(DISTINCT r.order_id) AS refunded_orders,
    ROUND(SUM(COALESCE(r.refund_amount, 0)), 2) AS refund_gmv,
    ROUND(
        100.0 * SUM(COALESCE(r.refund_amount, 0))
        / SUM(d.gmv), 2
    ) AS refund_rate_percentage
FROM delivered d
LEFT JOIN refunds r
    ON d.order_id = r.order_id
GROUP BY d.time_band
ORDER BY d.time_band;

-- Q9: Night orders by city

SELECT
    city,
    COUNT(DISTINCT order_id) AS night_orders,
    ROUND(SUM(gmv), 2) AS night_gmv,
    ROUND(AVG(gmv), 2) AS night_aov
FROM orders_clean
WHERE status = 'DELIVERED'
  AND created_at >= '2026-09-28'
  AND EXTRACT(HOUR FROM created_at) < 4
GROUP BY city
ORDER BY night_orders DESC;

-- Q10: Night contribution margin by city

WITH city_economics AS (
    SELECT
        city,
        COUNT(*) AS night_orders,
        SUM(0.22 * (gmv - discount) + delivery_fee) AS net_revenue,
        SUM(7 + 58) AS variable_cost
    FROM orders_clean
    WHERE status = 'DELIVERED'
      AND created_at >= '2026-09-28'
      AND EXTRACT(HOUR FROM created_at) < 4
    GROUP BY city
)
SELECT
    city,
    night_orders,
    ROUND(net_revenue, 2) AS net_revenue,
    ROUND(variable_cost, 2) AS variable_cost,
    515200 AS night_store_cost,
    ROUND(net_revenue - variable_cost - 515200, 2)
        AS contribution_margin,
    ROUND(
        (net_revenue - variable_cost - 515200) / night_orders, 2
    ) AS contribution_per_order
FROM city_economics
ORDER BY contribution_margin;


-- Q11: Free delivery experiment impact

WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS night_orders
    FROM orders_clean
    WHERE status = 'DELIVERED'
      AND created_at >= '2026-09-28'
      AND EXTRACT(HOUR FROM created_at) < 4
    GROUP BY customer_id
),
experiment AS (
    SELECT
        e.customer_id,
        e.experiment_group,
        COALESCE(c.night_orders, 0) AS night_orders
    FROM experiment_assignment e
    LEFT JOIN customer_orders c
        ON e.customer_id = c.customer_id
)
SELECT
    experiment_group,
    COUNT(*) AS assigned_users,
    SUM(night_orders) AS total_night_orders,
    ROUND(AVG(night_orders), 4) AS orders_per_user
FROM experiment
GROUP BY experiment_group
ORDER BY experiment_group;

-- Q12: Contribution economics by experiment group

SELECT
    e.experiment_group,
    COUNT(DISTINCT o.order_id) AS night_orders,
    ROUND(SUM(o.gmv), 2) AS total_gmv,
    ROUND(
        SUM(0.22 * (o.gmv - o.discount) + o.delivery_fee), 2
    ) AS net_revenue,
    ROUND(SUM(7 + 58), 2) AS variable_cost,
    ROUND(
        SUM(0.22 * (o.gmv - o.discount) + o.delivery_fee)
        - SUM(7 + 58), 2
    ) AS contribution_margin,
    ROUND(
        (
            SUM(0.22 * (o.gmv - o.discount) + o.delivery_fee)
            - SUM(7 + 58)
        ) / COUNT(DISTINCT o.order_id), 2
    ) AS contribution_per_order
FROM experiment_assignment e
JOIN orders_clean o
    ON e.customer_id = o.customer_id
WHERE o.status = 'DELIVERED'
  AND o.created_at >= '2026-09-28'
  AND EXTRACT(HOUR FROM o.created_at) < 4
GROUP BY e.experiment_group
ORDER BY e.experiment_group;