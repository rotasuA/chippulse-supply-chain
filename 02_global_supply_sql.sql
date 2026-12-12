-- 1. JOIN + Calculated Metrics (Transit Days & Landed Cost per KG)
-- Filter to valid shipments so negative weights or missing freight don't skew averages
SELECT
    s.shipment_id,
    s.origin_country,
    s.dest_country,
    s.transport_mode,
    c.component_name,
    c.criticality_tier,
    CAST(julianday(s.arrival_date) - julianday(s.ship_date) AS INTEGER) AS transit_days,
    ROUND(
        (s.declared_value_usd + s.tariff_usd + s.freight_cost_usd) / s.weight_kg,
        2
    ) AS landed_cost_per_kg,
    s.disruption_flag
FROM fact_shipments s
JOIN dim_components c
    ON s.hs_code = c.hs_code
WHERE s.is_valid_shipment = 1
LIMIT 10;

-- 2. CTE + Window Function: Supplier Concentration Share (%) by Component Tier
WITH origin_tier_value AS (
    SELECT
        c.criticality_tier,
        s.origin_country,
        SUM(s.declared_value_usd) AS total_declared_usd
    FROM fact_shipments s
    JOIN dim_components c
        ON s.hs_code = c.hs_code
    WHERE s.is_valid_shipment = 1
    GROUP BY c.criticality_tier, s.origin_country
)
SELECT
    criticality_tier,
    origin_country,
    ROUND(total_declared_usd, 2) AS total_declared_usd,
    ROUND(
        100.0 * total_declared_usd / SUM(total_declared_usd) OVER (PARTITION BY criticality_tier),
        1
    ) AS concentration_pct,
    RANK() OVER (PARTITION BY criticality_tier ORDER BY total_declared_usd DESC) AS rank_in_tier
FROM origin_tier_value
ORDER BY criticality_tier, rank_in_tier;

-- 3. Reusable VIEW for downstream Python & Power BI
DROP VIEW IF EXISTS vw_corridor_kpis;
CREATE VIEW vw_corridor_kpis AS
SELECT
    s.shipment_id,
    s.origin_country,
    s.dest_country,
    s.origin_port,
    s.dest_port,
    s.transport_mode,
    s.hs_code,
    c.component_name,
    c.criticality_tier,
    c.dual_sourcing_feasibility,
    s.ship_date,
    s.arrival_date,
    substr(s.ship_date, 1, 7) AS ship_year_month,
    CAST(julianday(s.arrival_date) - julianday(s.ship_date) AS INTEGER) AS transit_days,
    s.weight_kg,
    s.declared_value_usd,
    s.tariff_usd,
    s.freight_cost_usd,
    ROUND(s.declared_value_usd + s.tariff_usd + s.freight_cost_usd, 2) AS total_landed_cost_usd,
    ROUND(
        (s.declared_value_usd + s.tariff_usd + s.freight_cost_usd) / s.weight_kg,
        2
    ) AS landed_cost_per_kg,
    s.disruption_flag
FROM fact_shipments s
JOIN dim_components c
    ON s.hs_code = c.hs_code
WHERE s.is_valid_shipment = 1;