-- SQLite. Each named query is exported separately by pipeline.py.
-- name: kpis
SELECT COUNT(*) AS orders, COUNT(DISTINCT customer_unique_id) AS customers,
 ROUND(SUM(item_value),2) AS merchandise_brl, ROUND(SUM(freight_value),2) AS freight_brl,
 ROUND(SUM(payment_value),2) AS payments_brl, ROUND(AVG(item_value),2) AS aov_brl,
 ROUND(100.0*AVG(late),2) AS late_pct, COUNT(late) AS delivery_observed,
 ROUND(AVG(review_score),2) AS avg_order_review, COUNT(review_score) AS reviewed_orders
FROM order_fact;
-- name: monthly
WITH m AS (SELECT month, COUNT(*) AS orders, COUNT(DISTINCT customer_unique_id) AS customers,
 ROUND(SUM(item_value),2) AS merchandise_brl, ROUND(AVG(item_value),2) AS aov_brl
 FROM order_fact GROUP BY month)
SELECT *, LAG(merchandise_brl) OVER (ORDER BY month) AS previous_observed_month_brl,
 CASE WHEN strftime('%Y-%m',date(month||'-01','-1 month'))=LAG(month) OVER (ORDER BY month)
 THEN ROUND(100.0*(merchandise_brl/LAG(merchandise_brl) OVER (ORDER BY month)-1),2) END AS mom_pct FROM m ORDER BY month;
-- name: states
SELECT customer_state, COUNT(*) AS orders, COUNT(DISTINCT customer_unique_id) AS customers,
 ROUND(SUM(item_value),2) AS merchandise_brl, ROUND(100.0*AVG(late),2) AS late_pct,
 COUNT(late) AS delivery_observed FROM order_fact GROUP BY customer_state ORDER BY merchandise_brl DESC;
-- name: categories
SELECT category, COUNT(*) AS items, COUNT(DISTINCT order_id) AS orders,
 ROUND(SUM(price),2) AS merchandise_brl, DENSE_RANK() OVER (ORDER BY SUM(price) DESC) AS sales_rank
FROM item_fact GROUP BY category ORDER BY merchandise_brl DESC;
-- name: payments
SELECT payment_type, COUNT(*) AS payment_records, COUNT(DISTINCT p.order_id) AS orders_using_method,
 ROUND(SUM(p.payment_value),2) AS payments_brl,
 ROUND(100.0*SUM(p.payment_value)/NULLIF(SUM(SUM(p.payment_value)) OVER (),0),2) AS payment_value_share_pct
FROM payments p JOIN order_fact o ON p.order_id=o.order_id GROUP BY payment_type ORDER BY payments_brl DESC;
-- name: sellers
WITH seller_order AS (SELECT seller_id,order_id,SUM(price) AS merchandise_brl FROM item_fact GROUP BY seller_id,order_id)
SELECT s.seller_id, COALESCE(d.seller_state,'Unknown') AS seller_state, COUNT(*) AS orders,
 ROUND(SUM(s.merchandise_brl),2) AS merchandise_brl, ROUND(AVG(o.delivery_days),2) AS avg_order_delivery_days,
 ROUND(100.0*AVG(o.late),2) AS order_late_pct, COUNT(o.late) AS delivery_observed
FROM seller_order s JOIN order_fact o ON s.order_id=o.order_id LEFT JOIN sellers d ON s.seller_id=d.seller_id
GROUP BY s.seller_id,d.seller_state ORDER BY merchandise_brl DESC;
-- name: repeat_purchase
WITH c AS (SELECT customer_unique_id, COUNT(*) AS orders, SUM(item_value) AS spend FROM order_fact GROUP BY customer_unique_id)
SELECT COUNT(*) AS customers, SUM(CASE WHEN orders>1 THEN 1 ELSE 0 END) AS repeat_customers,
 ROUND(100.0*AVG(CASE WHEN orders>1 THEN 1.0 ELSE 0 END),2) AS repeat_customer_pct,
 ROUND(AVG(spend),2) AS avg_observed_customer_spend_brl FROM c;
-- name: cohorts
WITH firsts AS (SELECT customer_unique_id, MIN(month) AS cohort FROM order_fact GROUP BY customer_unique_id),
 activity AS (SELECT DISTINCT f.customer_unique_id, f.cohort, o.month,
 (CAST(substr(o.month,1,4) AS INT)-CAST(substr(f.cohort,1,4) AS INT))*12 + CAST(substr(o.month,6,2) AS INT)-CAST(substr(f.cohort,6,2) AS INT) AS month_index
 FROM firsts f JOIN order_fact o ON f.customer_unique_id=o.customer_unique_id),
 sizes AS (SELECT cohort, COUNT(*) AS cohort_size FROM firsts GROUP BY cohort)
SELECT a.cohort, a.month_index, COUNT(*) AS active_customers, s.cohort_size,
 ROUND(100.0*COUNT(*)/s.cohort_size,2) AS retention_pct FROM activity a JOIN sizes s ON a.cohort=s.cohort
GROUP BY a.cohort,a.month_index,s.cohort_size ORDER BY a.cohort,a.month_index;
-- name: delivery_reviews
SELECT CASE WHEN late=1 THEN 'Late' WHEN late=0 THEN 'On time' ELSE 'Unknown' END AS delivery_status,
 COUNT(*) AS orders, COUNT(review_score) AS reviewed_orders, ROUND(AVG(review_score),2) AS avg_review
FROM order_fact GROUP BY 1;
-- name: order_status
SELECT order_status, COUNT(*) AS orders FROM orders GROUP BY order_status ORDER BY orders DESC;
