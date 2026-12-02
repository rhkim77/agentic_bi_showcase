"""Reference queries for the preset questions of the workbench.

Each entry is one hand-written reading of a preset question, built from the KPI definitions in the
data agents' glossary (`scripts/provision_cymbal_caa_agents.py`). The workbench runs the matching
entry next to a live run and shows the rows beside the two answers. Nothing is graded automatically:
a question can have more than one defensible reading, and each entry states the reading it uses.
"""

from __future__ import annotations

from datetime import datetime, timezone
import os
import re
import time
from typing import Any

import google.auth
from google.auth.transport.requests import AuthorizedSession

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT", "ryan-sandbox-agent")
DATASET_ID = os.environ.get("BQ_DATASET_ID") or os.environ.get("CYMBAL_DATASET_ID") or "cymbal_enterprise_dw"
MAX_ROWS = 20

_VIP = """vip AS (
  SELECT user_id
  FROM `{T}.order_items`
  GROUP BY user_id
  HAVING SUM(sale_price) >= 500 OR COUNT(DISTINCT order_id) >= 5
)"""

_VIP_BY_SOURCE = _VIP + """,
vip_30d AS (
  SELECT u.traffic_source,
         COUNT(DISTINCT oi.user_id) AS vip_customer_count,
         ROUND(SUM(oi.sale_price), 2) AS total_gross_revenue,
         ROUND(SAFE_DIVIDE(SUM(oi.sale_price), COUNT(DISTINCT oi.order_id)), 2) AS average_order_value
  FROM `{T}.order_items` AS oi
  JOIN vip USING (user_id)
  JOIN `{T}.users` AS u ON u.id = oi.user_id
  WHERE oi.created_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
  GROUP BY u.traffic_source
)"""

_SQL_VIP_BY_SOURCE = "WITH " + _VIP_BY_SOURCE + """
SELECT * FROM vip_30d ORDER BY total_gross_revenue DESC"""

_SQL_VIP_TOP3_AOV_SHARE = "WITH " + _VIP_BY_SOURCE + """
SELECT traffic_source,
       vip_customer_count,
       total_gross_revenue,
       average_order_value,
       ROUND(vip_customer_count * 100.0 / SUM(vip_customer_count) OVER (), 2) AS vip_customer_share_pct
FROM vip_30d
ORDER BY average_order_value DESC
LIMIT 3"""

_SQL_VIP_PLUS_CART = "WITH " + _VIP_BY_SOURCE + """,
sessions AS (
  SELECT session_id, traffic_source,
         MAX(IF(event_type = 'cart', 1, 0)) AS has_cart,
         MAX(IF(event_type = 'purchase', 1, 0)) AS has_purchase
  FROM `{T}.events`
  WHERE created_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 14 DAY)
  GROUP BY session_id, traffic_source
),
cart_14d AS (
  SELECT traffic_source,
         COUNT(DISTINCT IF(has_cart = 1, session_id, NULL)) AS cart_sessions_14d,
         ROUND(SAFE_DIVIDE(COUNT(DISTINCT IF(has_cart = 1 AND has_purchase = 0, session_id, NULL)) * 100.0,
                           COUNT(DISTINCT IF(has_cart = 1, session_id, NULL))), 2) AS cart_abandonment_rate_pct
  FROM sessions
  GROUP BY traffic_source
)
SELECT v.traffic_source, v.vip_customer_count, v.total_gross_revenue, v.average_order_value,
       c.cart_sessions_14d, c.cart_abandonment_rate_pct
FROM vip_30d AS v
LEFT JOIN cart_14d AS c USING (traffic_source)
ORDER BY v.total_gross_revenue DESC"""

_SQL_DC_ALL = """WITH lead AS (
  SELECT p.distribution_center_id AS dc_id,
         ROUND(AVG(TIMESTAMP_DIFF(oi.delivered_at, oi.shipped_at, DAY)), 2) AS avg_delivery_lead_time_days,
         COUNT(*) AS delivered_items
  FROM `{T}.order_items` AS oi
  JOIN `{T}.products` AS p ON p.id = oi.product_id
  WHERE oi.shipped_at IS NOT NULL AND oi.delivered_at IS NOT NULL
  GROUP BY dc_id
),
unsold AS (
  SELECT product_distribution_center_id AS dc_id,
         ROUND(SUM(IF(sold_at IS NULL, cost, 0)), 2) AS unsold_inventory_holding_cost
  FROM `{T}.inventory_items`
  GROUP BY dc_id
)
SELECT dc.name AS distribution_center, l.avg_delivery_lead_time_days, l.delivered_items,
       u.unsold_inventory_holding_cost
FROM `{T}.distribution_centers` AS dc
LEFT JOIN lead AS l ON l.dc_id = dc.id
LEFT JOIN unsold AS u ON u.dc_id = dc.id
ORDER BY dc.id"""

_SQL_DC_OUTERWEAR_SEED = """WITH lead AS (
  SELECT p.distribution_center_id AS dc_id,
         ROUND(AVG(TIMESTAMP_DIFF(oi.delivered_at, oi.shipped_at, DAY)), 2) AS avg_delivery_lead_time_days,
         COUNT(*) AS delivered_items
  FROM `{T}.order_items` AS oi
  JOIN `{T}.products` AS p ON p.id = oi.product_id
  WHERE oi.order_id >= 9900000
    AND p.department = 'Women' AND p.category = 'Outerwear & Coats'
    AND oi.shipped_at IS NOT NULL AND oi.delivered_at IS NOT NULL
  GROUP BY dc_id
),
unsold AS (
  SELECT product_distribution_center_id AS dc_id,
         ROUND(SUM(IF(sold_at IS NULL, cost, 0)), 2) AS unsold_cost_all_womens_outerwear,
         ROUND(SUM(IF(sold_at IS NULL AND id >= 9900000, cost, 0)), 2) AS unsold_cost_seed_rows_only
  FROM `{T}.inventory_items`
  WHERE product_department = 'Women' AND product_category = 'Outerwear & Coats'
  GROUP BY dc_id
)
SELECT dc.name AS distribution_center, l.avg_delivery_lead_time_days, l.delivered_items,
       u.unsold_cost_all_womens_outerwear, u.unsold_cost_seed_rows_only
FROM `{T}.distribution_centers` AS dc
JOIN lead AS l ON l.dc_id = dc.id
LEFT JOIN unsold AS u ON u.dc_id = dc.id
ORDER BY dc.id"""

_SQL_DORMANT = """SELECT u.traffic_source, COUNT(*) AS dormant_customer_count
FROM `{T}.users` AS u
WHERE NOT EXISTS (
  SELECT 1 FROM `{T}.orders` AS o
  WHERE o.user_id = u.id
    AND o.created_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 90 DAY)
)
GROUP BY u.traffic_source
ORDER BY dormant_customer_count DESC"""

_SQL_FAN_VIP = "WITH " + _VIP + """
SELECT COUNT(DISTINCT oi.order_id) AS vip_order_count,
       ROUND(SUM(oi.sale_price), 2) AS gross_demand
FROM `{T}.order_items` AS oi
JOIN vip USING (user_id)
WHERE oi.order_id >= 9900000
  AND oi.created_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)"""

_SQL_FAN_DC_OUTERWEAR = """WITH lead AS (
  SELECT p.distribution_center_id AS dc_id,
         ROUND(AVG(TIMESTAMP_DIFF(oi.delivered_at, oi.shipped_at, DAY)), 2) AS avg_delivery_lead_time_days
  FROM `{T}.order_items` AS oi
  JOIN `{T}.products` AS p ON p.id = oi.product_id
  WHERE oi.order_id >= 9900000
    AND p.department = 'Women' AND p.category = 'Outerwear & Coats'
    AND oi.shipped_at IS NOT NULL AND oi.delivered_at IS NOT NULL
  GROUP BY dc_id
),
unsold AS (
  SELECT product_distribution_center_id AS dc_id,
         ROUND(SUM(IF(sold_at IS NULL, cost, 0)), 2) AS unsold_cost_all_womens_outerwear
  FROM `{T}.inventory_items`
  WHERE product_department = 'Women' AND product_category = 'Outerwear & Coats'
  GROUP BY dc_id
)
SELECT dc.name AS distribution_center, l.avg_delivery_lead_time_days,
       u.unsold_cost_all_womens_outerwear
FROM `{T}.distribution_centers` AS dc
JOIN lead AS l ON l.dc_id = dc.id
LEFT JOIN unsold AS u ON u.dc_id = dc.id
ORDER BY dc.id"""

_SQL_FAN_BRAND = """SELECT p.brand,
       ROUND(AVG(SAFE_DIVIDE(p.retail_price - p.cost, p.retail_price) * 100), 2) AS unit_gross_margin_pct,
       ROUND(COUNTIF(oi.status IN ('Returned', 'Cancelled')) * 100.0 / NULLIF(COUNT(*), 0), 2) AS return_and_cancellation_rate_pct,
       ROUND(SUM(IF(oi.status NOT IN ('Returned', 'Cancelled'), oi.sale_price - p.cost, 0)), 2) AS realized_gross_profit,
       COUNT(*) AS order_items
FROM `{T}.order_items` AS oi
JOIN `{T}.products` AS p ON p.id = oi.product_id
WHERE oi.order_id >= 9900000
  AND p.department = 'Women' AND p.category = 'Outerwear & Coats'
GROUP BY p.brand
ORDER BY p.brand"""

_NOTE_VIP = {
    "en": "Reading used: a VIP is a customer whose lifetime spend is at least $500 or who has at least 5 orders (glossary definition). Count, revenue and AOV cover those customers' order items created in the last 30 days, grouped by the customer's traffic source.",
    "ko": "적용한 해석: VIP는 누적 구매액이 $500 이상이거나 주문이 5건 이상인 고객입니다(Glossary 정의). 고객 수, 매출, AOV는 이 고객들의 최근 30일 Order Item을 고객의 Traffic Source별로 집계했습니다.",
}

_SQL_STORE_BY_YEAR = """SELECT d.d_year AS year,
       ROUND(SUM(ss.ss_ext_sales_price), 2) AS net_sales,
       ROUND(SUM(ss.ss_net_profit), 2) AS net_profit
FROM `{T}.store_sales` AS ss
JOIN `{T}.date_dim` AS d ON ss.ss_sold_date_sk = d.d_date_sk
GROUP BY year
ORDER BY year"""

_SQL_CATALOG_BY_YEAR = """SELECT d.d_year AS year,
       ROUND(SUM(cs.cs_ext_sales_price), 2) AS net_sales,
       ROUND(SUM(cs.cs_net_profit), 2) AS net_profit
FROM `{T}.catalog_sales` AS cs
JOIN `{T}.date_dim` AS d ON cs.cs_sold_date_sk = d.d_date_sk
GROUP BY year
ORDER BY year"""

_SQL_DC_RECENT_ORDERS = """WITH lead AS (
  SELECT p.distribution_center_id AS dc_id,
         ROUND(AVG(TIMESTAMP_DIFF(oi.delivered_at, oi.shipped_at, DAY)), 2) AS avg_delivery_lead_time_days
  FROM `{T}.order_items` AS oi
  JOIN `{T}.products` AS p ON p.id = oi.product_id
  WHERE oi.order_id >= 9900000
    AND oi.shipped_at IS NOT NULL AND oi.delivered_at IS NOT NULL
  GROUP BY dc_id
),
unsold AS (
  SELECT product_distribution_center_id AS dc_id,
         ROUND(SUM(IF(sold_at IS NULL, cost, 0)), 2) AS unsold_inventory_holding_cost
  FROM `{T}.inventory_items`
  GROUP BY dc_id
)
SELECT dc.name AS distribution_center, l.avg_delivery_lead_time_days,
       u.unsold_inventory_holding_cost
FROM `{T}.distribution_centers` AS dc
JOIN lead AS l ON l.dc_id = dc.id
LEFT JOIN unsold AS u ON u.dc_id = dc.id
ORDER BY dc.id"""

_SQL_VIP_PLUS_DORMANT_90D = "WITH " + _VIP_BY_SOURCE + """,
dormant AS (
  SELECT u.traffic_source, COUNT(*) AS dormant_customer_count
  FROM `{T}.users` AS u
  WHERE NOT EXISTS (
    SELECT 1 FROM `{T}.orders` AS o
    WHERE o.user_id = u.id
      AND o.created_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 90 DAY)
  )
  GROUP BY u.traffic_source
)
SELECT v.traffic_source, v.vip_customer_count, v.total_gross_revenue, v.average_order_value,
       d.dormant_customer_count
FROM vip_30d AS v
LEFT JOIN dormant AS d USING (traffic_source)
ORDER BY v.total_gross_revenue DESC"""

_SQL_OUTERWEAR_DISCOUNT = """SELECT p.brand,
       ROUND(AVG(p.retail_price), 2) AS avg_retail_price,
       ROUND(AVG(oi.sale_price), 2) AS avg_sale_price,
       ROUND(AVG(SAFE_DIVIDE(p.retail_price - oi.sale_price, p.retail_price) * 100), 2) AS avg_discount_rate_pct
FROM `{T}.order_items` AS oi
JOIN `{T}.products` AS p ON p.id = oi.product_id
WHERE oi.order_id >= 9900000
  AND p.department = 'Women' AND p.category = 'Outerwear & Coats'
GROUP BY p.brand
ORDER BY p.brand"""

_SQL_STORE_SALES_RETURNS_BY_YEAR = """WITH sales AS (
  SELECT d.d_year AS year, ROUND(SUM(ss.ss_ext_sales_price), 2) AS net_sales
  FROM `{T}.store_sales` AS ss
  JOIN `{T}.date_dim` AS d ON ss.ss_sold_date_sk = d.d_date_sk
  GROUP BY year
),
returns AS (
  SELECT d.d_year AS year, ROUND(SUM(sr.sr_return_amt), 2) AS total_return_amt
  FROM `{T}.store_returns` AS sr
  JOIN `{T}.date_dim` AS d ON sr.sr_returned_date_sk = d.d_date_sk
  GROUP BY year
)
SELECT s.year, s.net_sales, r.total_return_amt
FROM sales AS s
LEFT JOIN returns AS r USING (year)
ORDER BY s.year"""

_SQL_FAN_BRAND_RETURN = """SELECT p.brand,
       ROUND(COUNTIF(oi.status IN ('Returned', 'Cancelled')) * 100.0 / NULLIF(COUNT(*), 0), 2) AS return_and_cancellation_rate_pct
FROM `{T}.order_items` AS oi
JOIN `{T}.products` AS p ON p.id = oi.product_id
WHERE oi.order_id >= 9900000
  AND p.department = 'Women' AND p.category = 'Outerwear & Coats'
GROUP BY p.brand
ORDER BY p.brand"""

_SQL_FAN_DC_LEAD_ONLY = """SELECT dc.name AS distribution_center,
       ROUND(AVG(TIMESTAMP_DIFF(oi.delivered_at, oi.shipped_at, DAY)), 2) AS avg_delivery_lead_time_days
FROM `{T}.order_items` AS oi
JOIN `{T}.products` AS p ON p.id = oi.product_id
JOIN `{T}.distribution_centers` AS dc ON dc.id = p.distribution_center_id
WHERE oi.order_id >= 9900000
  AND p.department = 'Women' AND p.category = 'Outerwear & Coats'
  AND oi.shipped_at IS NOT NULL AND oi.delivered_at IS NOT NULL
GROUP BY dc.id, dc.name
ORDER BY dc.id"""

_SQL_WEB_BY_SITE = """WITH sales AS (
  SELECT ws_web_site_sk AS site_sk,
         SUM(ws_ext_sales_price) AS net_sales,
         SUM(ws_net_profit) AS net_profit
  FROM `{T}.web_sales`
  GROUP BY site_sk
),
rets AS (
  SELECT ws.ws_web_site_sk AS site_sk,
         SUM(wr.wr_return_amt) AS return_amount
  FROM `{T}.web_returns` AS wr
  JOIN `{T}.web_sales` AS ws
    ON wr.wr_item_sk = ws.ws_item_sk AND wr.wr_order_number = ws.ws_order_number
  GROUP BY site_sk
)
SELECT w.web_name AS web_site_name,
       ROUND(SUM(s.net_sales), 2) AS net_sales,
       ROUND(SUM(s.net_profit), 2) AS net_profit,
       ROUND(SUM(COALESCE(r.return_amount, 0.0)), 2) AS return_amount
FROM `{T}.web_site` AS w
JOIN sales AS s ON s.site_sk = w.web_site_sk
LEFT JOIN rets AS r ON r.site_sk = w.web_site_sk
GROUP BY w.web_name
ORDER BY net_sales DESC"""

_SQL_VIP_REV_ONLY_30D = "WITH " + _VIP_BY_SOURCE + """
SELECT traffic_source, vip_customer_count, total_gross_revenue
FROM vip_30d
ORDER BY total_gross_revenue DESC"""

_SQL_BRAND_RETURN_PROFIT = """SELECT p.brand,
       ROUND(COUNTIF(oi.status IN ('Returned', 'Cancelled')) * 100.0 / NULLIF(COUNT(*), 0), 2) AS return_and_cancellation_rate_pct,
       ROUND(SUM(IF(oi.status NOT IN ('Returned', 'Cancelled'), oi.sale_price - p.cost, 0)), 2) AS realized_gross_profit
FROM `{T}.order_items` AS oi
JOIN `{T}.products` AS p ON p.id = oi.product_id
WHERE oi.order_id >= 9900000
  AND p.brand IN ('Nordic Luxe', 'TheLook Atelier')
GROUP BY p.brand
ORDER BY p.brand"""

_SQL_CATALOG_CALL_CENTER_SHIP = """SELECT cc.cc_name, sm.sm_type,
       ROUND(SUM(cs.cs_net_profit), 2) AS net_profit
FROM `{T}.catalog_sales` AS cs
JOIN `{T}.call_center` AS cc ON cs.cs_call_center_sk = cc.cc_call_center_sk
JOIN `{T}.ship_mode` AS sm ON cs.cs_ship_mode_sk = sm.sm_ship_mode_sk
GROUP BY cc.cc_name, sm.sm_type
ORDER BY net_profit DESC
LIMIT 20"""

_SQL_STORE_TOP5_REASONS = """SELECT r.r_reason_desc,
       ROUND(SUM(sr.sr_return_amt), 2) AS total_return_amt,
       COUNT(*) AS return_item_count
FROM `{T}.store_returns` AS sr
JOIN `{T}.reason` AS r ON sr.sr_reason_sk = r.r_reason_sk
GROUP BY r.r_reason_desc
ORDER BY total_return_amt DESC
LIMIT 5"""

_SQL_CHANNELS_BY_YEAR = """WITH store AS (
  SELECT d.d_year AS year, SUM(ss.ss_net_profit) AS net_profit
  FROM `{T}.store_sales` AS ss JOIN `{T}.date_dim` AS d ON ss.ss_sold_date_sk = d.d_date_sk
  GROUP BY year
),
catalog AS (
  SELECT d.d_year AS year, SUM(cs.cs_net_profit) AS net_profit
  FROM `{T}.catalog_sales` AS cs JOIN `{T}.date_dim` AS d ON cs.cs_sold_date_sk = d.d_date_sk
  GROUP BY year
),
web AS (
  SELECT d.d_year AS year, SUM(ws.ws_net_profit) AS net_profit
  FROM `{T}.web_sales` AS ws JOIN `{T}.date_dim` AS d ON ws.ws_sold_date_sk = d.d_date_sk
  GROUP BY year
)
SELECT store.year,
       ROUND(store.net_profit, 2) AS store_net_profit,
       ROUND(catalog.net_profit, 2) AS catalog_net_profit,
       ROUND(web.net_profit, 2) AS web_net_profit
FROM store
JOIN catalog USING (year)
JOIN web USING (year)
ORDER BY year"""

REFERENCES: list[dict[str, Any]] = [
    {
        "id": "vip_revenue_aov_by_source_30d",
        "questions": [
            "Show VIP customer count, total gross revenue, and average order value (AOV) by acquisition traffic source over the last 30 days.",
        ],
        "note": _NOTE_VIP,
        "queries": [{"label": {"en": "VIP customers by traffic source, last 30 days", "ko": "Traffic Source별 VIP 고객, 최근 30일"}, "sql": _SQL_VIP_BY_SOURCE}],
    },
    {
        "id": "outerwear_brand_margin_and_profit",
        "questions": [
            "For Women's Outerwear & Coats (order_id >= 9900000), compare gross margin % (from product retail_price and cost), return and cancellation rate %, and realized gross profit by brand.",
            "For Women's Outerwear & Coats (order_id >= 9900000), compare gross margin %, return and cancellation rate %, and realized gross profit by brand.",
        ],
        "note": {
            "en": "Reading used: Women / Outerwear & Coats order items with order_id >= 9900000, grouped by brand. Unit gross margin % uses (retail_price - cost) / retail_price; return & cancellation rate counts Returned or Cancelled items; realized gross profit sums (sale_price - cost) on non-returned, non-cancelled items.",
            "ko": "적용한 해석: order_id >= 9900000 조건의 Women / Outerwear & Coats Order Item을 Brand별로 집계했습니다. Gross Margin %는 (retail_price - cost) / retail_price, 반품·취소율은 Returned/Cancelled 비율, 실현 이익은 반품·취소 제외 건의 (sale_price - cost) 합계입니다.",
        },
        "queries": [{"label": {"en": "Women's Outerwear: margin %, return rate % and realized profit by brand", "ko": "Women's Outerwear: Brand별 Margin %, 반품률 %, 실현 이익"}, "sql": _SQL_FAN_BRAND}],
    },
    {
        "id": "vip_plus_cart_abandonment_14d",
        "questions": [
            "Keep those exact 30-day VIP-only columns from the previous result (VIP customer count, VIP gross revenue, and VIP AOV, all restricted to VIP customers only) and join our 14-day cart session count and cart abandonment rate (%) for each traffic_source.",
            "Keep those exact columns from the previous result and join our 14-day cart session count and cart abandonment rate (%) for each traffic_source.",
        ],
        "note": {
            "en": "Assumes the previous turn was the default S1 question. Reading used here: all three S1 columns stay restricted to VIP customers (Search gross revenue ~$88.3K), joined with 14-day cart sessions and cart abandonment rate (%) from events by traffic source. Both pipelines often compute gross revenue and AOV across all customers in each channel (~$608.5K for Search) while keeping vip_customer_count VIP-only — an ambiguity in the follow-up wording rather than a join failure.",
            "ko": "직전 Turn이 S1 기본 질문이었다고 가정합니다. 이 기준 SQL은 S1의 세 Column을 모두 VIP 고객 한정(Search 매출 약 $88.3K)으로 유지한 뒤 events의 최근 14일 Cart Session 수와 이탈률을 결합했습니다. 반면 두 Pipeline은 후속 질문 해석 시 VIP 고객 수만 VIP로 두고 매출·AOV는 채널 전체 고객 기준(Search 약 $608.5K)으로 집계하는 경우가 많으며, 이는 후속 질문 표현의 모호성에 따른 해석 차이입니다.",
        },
        "queries": [{"label": {"en": "VIP columns plus 14-day cart sessions and abandonment", "ko": "VIP Column + 14일 Cart Session 및 이탈률"}, "sql": _SQL_VIP_PLUS_CART}],
    },
    {
        "id": "vip_top3_channels_by_aov_and_share",
        "questions": [
            "From those exact acquisition channels in our previous 30-day VIP query, rank the top 3 channels by VIP AOV (VIP customers only) and show each channel's share of total 30-day VIP customers (%).",
        ],
        "note": {
            "en": "Assumes the previous turn was the default 30-day VIP S1 question. Reading used here: all metrics stay restricted to VIP customers over the last 30 days, ranked top 3 by VIP AOV descending, with VIP share defined as each channel's percentage of total 30-day VIP customers.",
            "ko": "직전 Turn이 S1 기본 30일 VIP 질문이었다고 가정합니다. 이 기준 SQL은 최근 30일 VIP 고객 한정 코호트를 유지한 채 VIP AOV 상위 3개 채널을 정렬하고, VIP Share는 전체 30일 VIP 고객 수 대비 채널 점유율(%)로 계산했습니다.",
        },
        "queries": [{"label": {"en": "Top 3 channels by VIP AOV and 30-day VIP share", "ko": "VIP AOV 상위 3개 채널 및 30일 VIP 점유율"}, "sql": _SQL_VIP_TOP3_AOV_SHARE}],
    },
    {
        "id": "dc_lead_time_unsold_all",
        "questions": [
            "Now pivot to Supply Chain: compare average delivery lead time in days and unsold inventory holding cost ($) across all distribution centers.",
        ],
        "note": {
            "en": "Reading used: no date or product filter. Lead time is the average whole days from shipped to delivered over all delivered order items, by the distribution center of the product. Holding cost is the summed cost of inventory rows that have no sold date.",
            "ko": "적용한 해석: 기간과 상품 조건 없이 전체 데이터를 대상으로 했습니다. Lead Time은 배송 완료된 모든 Order Item의 출고~배송 일수 평균이며 상품의 Distribution Center 기준입니다. Holding Cost는 판매일이 없는 Inventory 행의 원가 합계입니다.",
        },
        "queries": [{"label": {"en": "Lead time and unsold inventory cost by distribution center", "ko": "Distribution Center별 Lead Time 및 미판매 재고 원가"}, "sql": _SQL_DC_ALL}],
    },
    {
        "id": "dc_lead_time_unsold_outerwear_seed",
        "questions": [
            "Compare average delivery lead time in days and unsold inventory holding cost ($) by distribution center for Women's Outerwear (order_id >= 9900000).",
        ],
        "note": {
            "en": "Reading used: lead time over order items with order_id >= 9900000 for Women / Outerwear & Coats products. The question does not say whether the order_id filter also limits inventory, so holding cost is shown both ways: all Women's Outerwear inventory, and seeded inventory rows only.",
            "ko": "적용한 해석: Lead Time은 order_id >= 9900000이면서 Women / Outerwear & Coats 상품인 Order Item 기준입니다. order_id 조건이 Inventory에도 적용되는지 질문에 명시되지 않아 Holding Cost는 두 가지로 표시합니다: Women's Outerwear 전체 Inventory, 그리고 Seed 행만.",
        },
        "queries": [{"label": {"en": "Women's Outerwear: lead time and unsold cost by distribution center", "ko": "Women's Outerwear: Distribution Center별 Lead Time 및 미판매 원가"}, "sql": _SQL_DC_OUTERWEAR_SEED}],
    },
    {
        "id": "dormant_customers_by_source_90d",
        "questions": [
            "Count dormant customers with zero orders in the last 90 days by traffic source.",
        ],
        "note": {
            "en": "Reading used: every registered user with no order created in the last 90 days (glossary definition), including users who never ordered, grouped by the user's traffic source.",
            "ko": "적용한 해석: 최근 90일 동안 생성된 주문이 없는 모든 등록 사용자(Glossary 정의)이며 주문 이력이 전혀 없는 사용자도 포함합니다. 사용자의 Traffic Source별로 집계했습니다.",
        },
        "queries": [{"label": {"en": "Dormant customers by traffic source", "ko": "Traffic Source별 휴면 고객"}, "sql": _SQL_DORMANT}],
    },
    {
        "id": "outerwear_profit_three_domains",
        "questions": [
            "Why is Women's Outerwear & Coats realized profit dropping despite strong VIP sales? Run a parallel cross-domain analysis across: (1) all-category last 30-day VIP orders & gross demand where order_id >= 9900000 (without product category filter), (2) Women's 'Outerwear & Coats' unit margin %, return rate %, and realized profit by brand (order_id >= 9900000), and (3) recent Women's Outerwear average delivery lead time in days and unsold inventory holding cost across all Women's Outerwear by distribution center (order_id >= 9900000 for delivery lead time).",
            "Why is Women's Outerwear & Coats realized profit dropping despite strong VIP sales? Run a parallel cross-domain analysis across: (1) last 30-day VIP orders and gross demand where order_id >= 9900000, (2) Women's 'Outerwear & Coats' unit margin %, return rate %, and realized profit by brand (order_id >= 9900000), and (3) recent Women's Outerwear average delivery lead time in days and unsold holding cost by distribution center (order_id >= 9900000).",
            "Why is Women's Outerwear & Coats realized profit dropping despite strong VIP sales? Run a parallel cross-domain analysis across: (1) last 30-day VIP orders & gross demand where order_id >= 9900000, (2) Women's 'Outerwear & Coats' unit margin %, return rate %, and realized profit by brand (order_id >= 9900000), and (3) recent Women's Outerwear average delivery lead time in days and unsold holding cost by distribution center (order_id >= 9900000).",
        ],
        "note": {
            "en": "Three queries, one per part of the question, each using the glossary formulas on rows with order_id >= 9900000. Part (1) covers all categories for 30-day VIP orders and gross demand; part (3) sums unsold cost across all Women's Outerwear inventory. These give the figures only; the explanation of why profit is dropping is the agents' own synthesis and has no reference here.",
            "ko": "질문의 세 부분에 각각 대응하는 Query 3개이며, 모두 order_id >= 9900000 행에 Glossary 계산식을 적용했습니다. (1)은 상품 카테고리 제한 없는 전체 30일 VIP 주문·매출이며, (3)은 Women's Outerwear 전체 미판매 재고 원가 합계입니다. 여기서는 수치만 제공합니다.",
        },
        "queries": [
            {"label": {"en": "(1) VIP orders and gross demand, last 30 days", "ko": "(1) VIP 주문 및 Gross Demand, 최근 30일"}, "sql": _SQL_FAN_VIP},
            {"label": {"en": "(2) Margin, return rate and realized profit by brand", "ko": "(2) Brand별 Margin, 반품률, 실현 이익"}, "sql": _SQL_FAN_BRAND},
            {"label": {"en": "(3) Lead time and unsold cost by distribution center", "ko": "(3) Distribution Center별 Lead Time 및 미판매 원가"}, "sql": _SQL_FAN_DC_OUTERWEAR},
        ],
    },
    {
        "id": "store_net_sales_profit_by_year",
        "questions": ["For the retail store channel, show net sales and net profit by year."],
        "note": {
            "en": "Reading used: net sales is the sum of ss_ext_sales_price and net profit the sum of ss_net_profit (glossary), by the year of the sale date. Sales rows without a sale date are left out. The retail channel data is fixed (1998 to 2003), so these values do not change over time.",
            "ko": "적용한 해석: Net Sales는 ss_ext_sales_price 합계, Net Profit은 ss_net_profit 합계이며(Glossary) 판매일의 연도로 묶었습니다. 판매일이 없는 행은 제외했습니다. 소매 채널 데이터는 1998~2003년 고정값이라 시간이 지나도 바뀌지 않습니다.",
        },
        "queries": [{"label": {"en": "Store channel net sales and net profit by year", "ko": "Store 채널 연도별 Net Sales와 Net Profit"}, "sql": _SQL_STORE_BY_YEAR}],
    },
    {
        "id": "channels_net_profit_by_year",
        "questions": ["Compare net profit by year across the retail store, catalog and web channels side by side in one table."],
        "note": {
            "en": "Reading used: net profit of each channel (ss_net_profit, cs_net_profit, ws_net_profit) by the year of the sale date, one row per year. The three fact tables are aggregated separately and joined on the year. Answering this in one query needs tables of three domains, so the To-Be router sends it to the warehouse-wide data agent.",
            "ko": "적용한 해석: 채널별 Net Profit(ss_net_profit, cs_net_profit, ws_net_profit)을 판매일의 연도로 묶어 연도당 한 행으로 냈습니다. Fact Table 세 개를 각각 집계한 뒤 연도로 Join했습니다. 한 Query로 답하려면 세 Domain의 Table이 필요하므로 To-Be Router는 Warehouse 전체 Data Agent로 보냅니다.",
        },
        "queries": [{"label": {"en": "Net profit by year: store, catalog and web", "ko": "연도별 Net Profit: Store, Catalog, Web"}, "sql": _SQL_CHANNELS_BY_YEAR}],
    },
    {
        "id": "dc_lead_time_unsold_recent_orders",
        "questions": ["Compare average delivery lead time in days and unsold inventory holding cost ($) across distribution centers for recent orders (order_id >= 9900000)."],
        "note": {
            "en": "Reading used: delivery lead time over order items with order_id >= 9900000, joined with total unsold inventory holding cost across each distribution center.",
            "ko": "적용한 해석: order_id >= 9900000 주문의 평균 배송 소요일과 해당 Distribution Center의 미판매 재고 원가 합계를 비교했습니다.",
        },
        "queries": [{"label": {"en": "Recent orders lead time and unsold inventory cost by DC", "ko": "최근 주문 DC별 배송 소요일 및 미판매 재고 원가"}, "sql": _SQL_DC_RECENT_ORDERS}],
    },
    {
        "id": "catalog_net_sales_profit_by_year",
        "questions": ["For the retail catalog channel, show net sales and net profit by year."],
        "note": {
            "en": "Reading used: catalog net sales (cs_ext_sales_price) and net profit (cs_net_profit) grouped by sale year (1998 to 2003).",
            "ko": "적용한 해석: Catalog 채널의 cs_ext_sales_price 합계와 cs_net_profit 합계를 판매 연도별로 집계했습니다.",
        },
        "queries": [{"label": {"en": "Catalog channel net sales and net profit by year", "ko": "Catalog 채널 연도별 Net Sales와 Net Profit"}, "sql": _SQL_CATALOG_BY_YEAR}],
    },
    {
        "id": "vip_plus_dormant_90d",
        "questions": ["Using the same traffic_source breakdown from our previous 30-day VIP result, add the count of dormant customers with zero orders in the last 90 days."],
        "note": {
            "en": "Reading used: combines the 30-day VIP cohort metrics from S1 #1 with 90-day dormant registered user counts by traffic_source.",
            "ko": "적용한 해석: S1 #1의 최근 30일 VIP 코호트 지표와 최근 90일 무주문 휴면 고객 수를 traffic_source별로 결합했습니다.",
        },
        "queries": [{"label": {"en": "30-day VIP metrics plus 90-day dormant customer count", "ko": "30일 VIP 지표 + 90일 휴면 고객 수"}, "sql": _SQL_VIP_PLUS_DORMANT_90D}],
    },
    {
        "id": "outerwear_brand_discount_rate",
        "questions": ["From those exact Women's Outerwear & Coats brands in our previous query (order_id >= 9900000), compare average unit retail_price, average actual sale_price, and average discount rate (%) by brand."],
        "note": {
            "en": "Reading used: Women / Outerwear & Coats order items with order_id >= 9900000, comparing average retail_price, sale_price, and discount % by brand.",
            "ko": "적용한 해석: order_id >= 9900000 조건의 Women / Outerwear & Coats 주문에 대해 Brand별 평균 정가, 실판매가, 할인율(%)을 비교했습니다.",
        },
        "queries": [{"label": {"en": "Women's Outerwear: avg retail vs sale price & discount %", "ko": "Women's Outerwear: Brand별 정가·실판매가·할인율"}, "sql": _SQL_OUTERWEAR_DISCOUNT}],
    },
    {
        "id": "store_sales_and_returns_by_year",
        "questions": ["For the retail store channel from our previous query, show net sales and total store return amount (sr_return_amt) by year."],
        "note": {
            "en": "Reading used: aggregates store_sales (ss_ext_sales_price) by sold year and store_returns (sr_return_amt) by return year.",
            "ko": "적용한 해석: Store 채널의 연도별 Net Sales(ss_ext_sales_price)와 반품액(sr_return_amt)을 연도별로 결합했습니다.",
        },
        "queries": [{"label": {"en": "Store channel net sales and return amount by year", "ko": "Store 채널 연도별 Net Sales 및 반품액"}, "sql": _SQL_STORE_SALES_RETURNS_BY_YEAR}],
    },
    {
        "id": "outerwear_2domain_brand_vs_dc",
        "questions": ["Run a parallel cross-domain check comparing Women's Outerwear return rate % by brand (order_id >= 9900000) alongside average delivery lead time by distribution center (order_id >= 9900000)."],
        "note": {
            "en": "Two parallel queries: (1) brand return & cancellation rate % on Women's Outerwear (order_id >= 9900000), and (2) delivery lead time in days by DC.",
            "ko": "병렬 실행 2개 쿼리: (1) Brand별 반품·취소율(%) 및 (2) Distribution Center별 평균 배송 소요일입니다.",
        },
        "queries": [
            {"label": {"en": "(1) Brand return & cancellation rate %", "ko": "(1) Brand별 반품·취소율 (%)"}, "sql": _SQL_FAN_BRAND_RETURN},
            {"label": {"en": "(2) Average delivery lead time by DC", "ko": "(2) Distribution Center별 평균 배송 소요일"}, "sql": _SQL_FAN_DC_LEAD_ONLY},
        ],
    },
    {
        "id": "web_channel_sales_profit_returns_by_site",
        "questions": ["For the retail web channel, show net sales, net profit and return amount by web site name."],
        "note": {
            "en": "Reading used: aggregates web_sales (ws_ext_sales_price, ws_net_profit) and joined web_returns (wr_return_amt) by web_site.web_name.",
            "ko": "적용한 해석: web_site 이름별 Web Sales 매출·이익과 Web Returns 반품액을 집계했습니다.",
        },
        "queries": [{"label": {"en": "Web channel sales, profit and returns by web site", "ko": "Web Site별 매출·이익·반품액"}, "sql": _SQL_WEB_BY_SITE}],
    },
    {
        "id": "vip_revenue_orders_by_source_30d",
        "questions": ["Show VIP customer count and total gross revenue by traffic_source over the last 30 days."],
        "note": {
            "en": "Reading used: VIP customer count and 30-day gross revenue by traffic_source (glossary VIP definition).",
            "ko": "적용한 해석: 최근 30일 traffic_source별 VIP 고객 수 및 총매출입니다.",
        },
        "queries": [{"label": {"en": "30-day VIP customer count and gross revenue", "ko": "최근 30일 VIP 고객 수 및 총매출"}, "sql": _SQL_VIP_REV_ONLY_30D}],
    },
    {
        "id": "outerwear_brand_return_vs_profit",
        "questions": ["Compare return and cancellation rate % and realized gross profit ($) between Nordic Luxe and TheLook Atelier (order_id >= 9900000)."],
        "note": {
            "en": "Reading used: return & cancellation rate % and realized gross profit for Nordic Luxe and TheLook Atelier where order_id >= 9900000.",
            "ko": "적용한 해석: order_id >= 9900000 조건에서 Nordic Luxe와 TheLook Atelier의 반품·취소율 및 실현 이익 비교입니다.",
        },
        "queries": [{"label": {"en": "Nordic Luxe vs TheLook Atelier return rate & profit", "ko": "Nordic Luxe vs TheLook Atelier 반품률·실현이익"}, "sql": _SQL_BRAND_RETURN_PROFIT}],
    },
    {
        "id": "catalog_profit_by_call_center_ship_mode",
        "questions": ["For the retail catalog channel, show net profit by call center name and ship mode type."],
        "note": {
            "en": "Reading used: catalog_sales cs_net_profit grouped by call_center.cc_name and ship_mode.sm_type, ordered by net_profit DESC (top 20).",
            "ko": "적용한 해석: catalog_sales의 cs_net_profit을 Call Center 이름과 Ship Mode 유형별로 집계해 상위 20건을 표시했습니다.",
        },
        "queries": [{"label": {"en": "Catalog net profit by call center & ship mode", "ko": "Call Center·Ship Mode별 Catalog Net Profit"}, "sql": _SQL_CATALOG_CALL_CENTER_SHIP}],
    },
    {
        "id": "store_top5_return_reasons",
        "questions": ["For the retail store channel, rank the top 5 return reasons by total return amount (sr_return_amt) and return item count."],
        "note": {
            "en": "Reading used: store_returns joined with reason on sr_reason_sk, ranked top 5 by summed sr_return_amt.",
            "ko": "적용한 해석: store_returns와 reason을 Join해 총 반품액(sr_return_amt) 상위 5개 반품 사유를 집계했습니다.",
        },
        "queries": [{"label": {"en": "Store top 5 return reasons by return amount", "ko": "Store 반품 사유 Top 5 (반품액·건수)"}, "sql": _SQL_STORE_TOP5_REASONS}],
    },
]


def normalize_question(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "")).strip().lower()


_INDEX = {normalize_question(q): ref for ref in REFERENCES for q in ref["questions"]}


def find_reference(prompt: str) -> dict[str, Any] | None:
    """Returns the reference entry whose preset question equals `prompt` (case and spacing ignored)."""
    return _INDEX.get(normalize_question(prompt))


def _run_query(sess: AuthorizedSession, sql: str) -> dict[str, Any]:
    base = f"https://bigquery.googleapis.com/bigquery/v2/projects/{PROJECT_ID}/queries"
    resp = sess.post(base, json={"query": sql, "useLegacySql": False, "timeoutMs": 30000, "maxResults": MAX_ROWS}, timeout=60)
    data = resp.json()
    if "error" in data:
        raise RuntimeError(data["error"].get("message", "BigQuery error"))
    job = data["jobReference"]
    deadline = time.monotonic() + 60
    while not data.get("jobComplete"):
        if time.monotonic() > deadline:
            raise TimeoutError("reference query did not finish in 60s")
        time.sleep(1)
        data = sess.get(f"{base}/{job['jobId']}", params={"location": job.get("location", "US"), "maxResults": MAX_ROWS}, timeout=60).json()
        if "error" in data:
            raise RuntimeError(data["error"].get("message", "BigQuery error"))
    columns = [f["name"] for f in data.get("schema", {}).get("fields", [])]
    rows = [[cell.get("v") for cell in row["f"]] for row in data.get("rows", [])[:MAX_ROWS]]
    return {"columns": columns, "rows": rows, "total_rows": int(data.get("totalRows", len(rows)))}


def run_reference(ref: dict[str, Any]) -> dict[str, Any]:
    """Runs the queries of one reference entry on BigQuery now. Blocking; call it from a thread."""
    out: dict[str, Any] = {
        "id": ref["id"],
        "note": ref["note"],
        "executed_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "dataset": f"{PROJECT_ID}.{DATASET_ID}",
        "queries": [],
    }
    creds, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"])
    sess = AuthorizedSession(creds)
    for q in ref["queries"]:
        sql = q["sql"].replace("{T}", f"{PROJECT_ID}.{DATASET_ID}")
        item: dict[str, Any] = {"label": q["label"], "sql": sql}
        try:
            item.update(_run_query(sess, sql))
        except Exception as exc:  # pylint: disable=broad-except
            item["error"] = f"{type(exc).__name__}: {exc}"[:300]
        out["queries"].append(item)
    return out
