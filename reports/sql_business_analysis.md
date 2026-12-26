# Zippto Night Owl ? SQL Business Analysis

## 1. Project Overview

This analysis evaluates Zippto's late-night order performance using SQL and DuckDB.

**Business objective:** Understand whether late-night orders generate sustainable business value or create profitability challenges.

## 2. Business Definitions

- **Launch date:** 28 September 2026
- **Night hours:** 00:00?03:59 IST
- **Day hours:** 04:00?23:59 IST
- **Order performance:** Based on delivered orders unless cancellation analysis is explicitly stated.
- **Repeat night customer:** A customer with at least two delivered night orders.
- **AOV:** Gross merchandise value divided by delivered orders.
- **Net GMV:** Gross GMV minus refunded GMV. Discounts are not subtracted for this metric.
- **Net revenue:** 22% of (GMV minus discount) plus delivery fee.
- **Night variable cost:** ?7 packaging + ?58 rider cost = ?65 per order.

## 3. SQL Business Questions and Findings

### Q1. What is the total number of delivered orders after cleaning?

**SQL**
```sql
SELECT COUNT(DISTINCT order_id) AS total_delivered_orders
FROM orders_clean
WHERE status = 'DELIVERED'
  AND COALESCE(is_test, FALSE) = FALSE;
```

**Verified answer:** 316,981 delivered orders.

**Business insight:** Establishes the delivered-order volume in the complete cleaned dataset. This is not limited to the post-launch analysis period.

### Q2. Which city generates the highest net GMV since launch?

**SQL**
```sql
WITH delivered AS (
    SELECT
        order_id,
        city,
        gmv
    FROM orders_clean
    WHERE status = 'DELIVERED'
      AND created_at >= TIMESTAMP '2026-09-28 00:00:00'
      AND COALESCE(is_test, FALSE) = FALSE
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
```

**Verified answer:**

| City | Net GMV |
|---|---:|
| Bengaluru | ₹32,123,771.74 |
| Mumbai | ₹29,164,027.49 |
| Gurugram | ₹17,017,372.66 |
| Hyderabad | ₹16,815,852.52 |

**Business insight:** Bengaluru contributes the highest net GMV, followed by Mumbai.

### Q3. What share of delivered orders occur during night hours?

**SQL**
```sql
SELECT
    COUNT(*) AS total_orders,
    SUM(CASE WHEN EXTRACT(HOUR FROM created_at) < 4
             THEN 1 ELSE 0 END) AS night_orders,
    ROUND(
        100.0 * SUM(CASE WHEN EXTRACT(HOUR FROM created_at) < 4
                         THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS night_order_share_pct
FROM orders_clean
WHERE status = 'DELIVERED'
  AND created_at >= TIMESTAMP '2026-09-28 00:00:00'
  AND COALESCE(is_test, FALSE) = FALSE;
```

**Verified answer:** 29,343 night orders out of 173,726 delivered orders; night share is **16.89%**.

**Business insight:** Night operations account for a meaningful share of delivered demand.

### Q4. How does average order value compare between Night and Day?

**SQL**
```sql
SELECT
    CASE WHEN EXTRACT(HOUR FROM created_at) < 4
         THEN 'Night' ELSE 'Day' END AS time_band,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(SUM(gmv) / COUNT(DISTINCT order_id), 2) AS AOV
FROM orders_clean
WHERE status = 'DELIVERED'
  AND created_at >= TIMESTAMP '2026-09-28 00:00:00'
  AND COALESCE(is_test, FALSE) = FALSE
GROUP BY time_band
ORDER BY time_band;
```

**Verified answer:**

| Time band | Delivered orders | AOV |
|---|---:|---:|
| Day | 144,383 | ?575.30 |
| Night | 29,343 | ?475.08 |

**Business insight:** Night AOV is approximately 17.42% lower than Day AOV.

### Q5. What is the on-time delivery percentage by time band?

**SQL**
```sql
SELECT
    CASE WHEN EXTRACT(HOUR FROM created_at) < 4
         THEN 'Night' ELSE 'Day' END AS time_band,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN delivered_minutes <= promised_minutes
             THEN 1 ELSE 0 END) AS on_time_orders,
    ROUND(
        100.0 * SUM(CASE WHEN delivered_minutes <= promised_minutes
                         THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS on_time_percentage
FROM orders_clean
WHERE status = 'DELIVERED'
  AND created_at >= TIMESTAMP '2026-09-28 00:00:00'
  AND COALESCE(is_test, FALSE) = FALSE
GROUP BY time_band
ORDER BY time_band;
```

**Verified answer:**

- Day: **66.58%**
- Night: **80.31%**

**Business insight:** Recorded night delivery performance is stronger than daytime performance. This is an observed difference and does not by itself establish its cause.

### Q6. What is the cancellation rate by time band?

**SQL**
```sql
SELECT
    CASE WHEN EXTRACT(HOUR FROM created_at) < 4
         THEN 'Night' ELSE 'Day' END AS time_band,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN status = 'CANCELLED'
             THEN 1 ELSE 0 END) AS cancelled_orders,
    ROUND(
        100.0 * SUM(CASE WHEN status = 'CANCELLED'
                         THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS cancellation_percentage
FROM orders_clean
WHERE created_at >= TIMESTAMP '2026-09-28 00:00:00'
  AND COALESCE(is_test, FALSE) = FALSE
GROUP BY time_band
ORDER BY time_band;
```

**Verified answer:**

| Time band | Total orders | Cancelled orders | Cancellation rate |
|---|---:|---:|---:|
| Day | 148,067 | 3,684 | 2.49% |
| Night | 30,596 | 1,253 | 4.10% |

**Business insight:** Night cancellation rate is higher and deserves operational investigation.

### Q7. What percentage of night customers place repeat night orders?

**SQL**
```sql
WITH night_customers AS (
    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS night_orders
    FROM orders_clean
    WHERE status = 'DELIVERED'
      AND created_at >= TIMESTAMP '2026-09-28 00:00:00'
      AND EXTRACT(HOUR FROM created_at) < 4
      AND COALESCE(is_test, FALSE) = FALSE
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS total_night_customers,
    SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END)
        AS repeat_night_customers,
    ROUND(
        100.0 * SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END)
        / COUNT(*),
        2
    ) AS repeat_customer_percentage
FROM night_customers;
```

**Verified answer:**

- Night customers: 8,968
- Repeat night customers: 7,687
- Repeat night customer rate: **85.72%**

**Business insight:** Night customers demonstrate strong repeat ordering behaviour.

### Q8. What is the refund GMV rate by original order time band?

**Metric definition:** Absolute refund GMV divided by gross GMV of delivered orders, classified using the original order timestamp.

**SQL**
```sql
WITH delivered AS (
    SELECT
        order_id,
        CASE WHEN EXTRACT(HOUR FROM created_at) < 4
             THEN 'Night' ELSE 'Day' END AS time_band,
        gmv
    FROM orders_clean
    WHERE status = 'DELIVERED'
      AND created_at >= TIMESTAMP '2026-09-28 00:00:00'
      AND COALESCE(is_test, FALSE) = FALSE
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
        100.0 * SUM(COALESCE(r.refund_amount, 0)) / SUM(d.gmv),
        2
    ) AS refund_rate_percentage
FROM delivered d
LEFT JOIN refunds r ON d.order_id = r.order_id
GROUP BY d.time_band
ORDER BY d.time_band;
```

**Verified answer:**

| Time band | Refunded orders | Refund GMV | Refund GMV / gross GMV |
|---|---:|---:|---:|
| Day | 4,320 | ?1,503,782.75 | 1.81% |
| Night | 1,357 | ?378,998.28 | 2.72% |

**Business insight:** Night refund GMV rate is higher than Day. This metric is based on refund amount relative to gross GMV, not the percentage of orders refunded.

### Q9. Which cities have the highest night order volumes?

**SQL**
```sql
SELECT
    city,
    COUNT(DISTINCT order_id) AS night_orders,
    ROUND(SUM(gmv), 2) AS night_gmv,
    ROUND(AVG(gmv), 2) AS night_aov
FROM orders_clean
WHERE status = 'DELIVERED'
  AND created_at >= TIMESTAMP '2026-09-28 00:00:00'
  AND EXTRACT(HOUR FROM created_at) < 4
  AND COALESCE(is_test, FALSE) = FALSE
GROUP BY city
ORDER BY night_orders DESC;
```

**Verified answer:**

| City | Night orders | Night GMV | Night AOV |
|---|---:|---:|---:|
| Bengaluru | 10,070 | ?4,806,626.25 | ?477.32 |
| Mumbai | 8,973 | ?4,243,680.65 | ?472.94 |
| Gurugram | 5,239 | ?2,469,618.56 | ?471.39 |
| Hyderabad | 5,061 | ?2,420,228.80 | ?478.21 |

**Total:** 29,343 night orders.

**Business insight:** Bengaluru has the highest night order volume.

### Q10. What is the night contribution margin by city after allocated store costs?

**SQL**
```sql
WITH city_economics AS (
    SELECT
        city,
        COUNT(*) AS night_orders,
        SUM(0.22 * (gmv - discount) + delivery_fee) AS net_revenue,
        SUM(7 + 58) AS variable_cost
    FROM orders_clean
    WHERE status = 'DELIVERED'
      AND created_at >= TIMESTAMP '2026-09-28 00:00:00'
      AND EXTRACT(HOUR FROM created_at) < 4
      AND COALESCE(is_test, FALSE) = FALSE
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
```

**Verified answer:**

| City | Night orders | Contribution margin | Contribution/order |
|---|---:|---:|---:|
| Hyderabad | 5,061 | -?263,896.17 | -?52.14 |
| Gurugram | 5,239 | -?265,379.95 | -?50.65 |
| Mumbai | 8,973 | -?84,421.58 | -?9.41 |
| Bengaluru | 10,070 | -?17,815.72 | -?1.77 |

**Business insight:** All four cities show negative contribution after allocated night store costs. Hyderabad has the most negative contribution per order.

**Cost assumption:** ?515,200 per city = 4 night-enabled stores ? ?2,300 per store per night ? 56 nights.

### Q11. What is the impact of the free-delivery experiment on night orders per assigned user?

**SQL**
```sql
WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS night_orders
    FROM orders_clean
    WHERE status = 'DELIVERED'
      AND created_at >= TIMESTAMP '2026-09-28 00:00:00'
      AND EXTRACT(HOUR FROM created_at) < 4
      AND COALESCE(is_test, FALSE) = FALSE
    GROUP BY customer_id
),
experiment AS (
    SELECT
        e.customer_id,
        e.experiment_group,
        COALESCE(c.night_orders, 0) AS night_orders
    FROM experiment_assignment e
    LEFT JOIN customer_orders c ON e.customer_id = c.customer_id
)
SELECT
    experiment_group,
    COUNT(*) AS assigned_users,
    SUM(night_orders) AS total_night_orders,
    ROUND(AVG(night_orders), 4) AS orders_per_user
FROM experiment
GROUP BY experiment_group
ORDER BY experiment_group;
```

**Verified answer:**

| Group | Assigned users | Night orders | Orders per assigned user |
|---|---:|---:|---:|
| Control | 20,902 | 13,589 | 0.6501 |
| Free delivery | 21,098 | 15,754 | 0.7467 |

**Orders per assigned user lift:** +14.85%.

**Business insight:** The treatment group generated more night orders per assigned user. This is an order-frequency result, not a conversion-rate result.

### Q12. How does variable contribution economics compare between experiment groups?

**SQL**
```sql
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
JOIN orders_clean o ON e.customer_id = o.customer_id
WHERE o.status = 'DELIVERED'
  AND o.created_at >= TIMESTAMP '2026-09-28 00:00:00'
  AND EXTRACT(HOUR FROM o.created_at) < 4
  AND COALESCE(o.is_test, FALSE) = FALSE
GROUP BY e.experiment_group
ORDER BY e.experiment_group;
```

**Verified answer:**

| Group | Night orders | Net revenue | Variable cost | Variable contribution | Contribution/order |
|---|---:|---:|---:|---:|---:|
| Control | 13,589 | ?1,725,602.99 | ?883,285.00 | ?842,317.99 | ?61.99 |
| Free delivery | 15,754 | ?1,610,978.58 | ?1,024,010.00 | ?586,968.58 | ?37.26 |

**Business insight:** Free delivery increased order frequency but reduced variable contribution per order. Q12 excludes fixed night store costs and should not be interpreted as fully loaded contribution.

## 4. Overall Business Conclusion

Zippto's night operations show strong repeat customer behaviour and better recorded on-time delivery performance. However, lower AOV, higher cancellation and refund rates, and negative contribution after allocated fixed store costs create profitability challenges.

The free-delivery experiment increased night orders per assigned user by 14.85%, but contribution per order was lower in the treatment group. Further margin-focused experimentation is recommended before broad rollout.

## 5. Methodology Notes and Limitations

- Analysis uses cleaned DuckDB tables.
- Q1 covers the complete cleaned dataset; Q2?Q12 use the post-launch period where specified.
- Night is defined using IST hours 00, 01, 02 and 03.
- Refunds are linked to original orders using `order_id_original`.
- Q8 classifies refunds by original order time and measures refund GMV divided by gross delivered GMV.
- Q10 allocates ?515,200 of fixed night store cost to each city, based on four enabled stores per city and 56 operating nights.
- Q12 reports variable contribution before fixed night store costs.
- Experiment frequency results should not be interpreted as conversion lift.
- Statistical significance and novelty effects are assessed separately in the experiment analysis.
- All currency values are in INR.
