# chippulse-supply-chain
End-to-end semiconductor &amp; critical supply chain risk analytics project (Excel, SQL, Python, Power BI)
## Business Problem
Semiconductor fabrication and critical material exports are heavily concentrated across specific regions. Relying solely on average transit times hides corridor instability, port congestion spikes, and single-country bottlenecks. **ChipPulse** audits raw trade logs, ranks supplier concentration, quantifies lead-time dispersion, and surfaces high-risk corridors in an interactive executive dashboard.

## Project Workflow & Artifacts
1. **Excel (`01_trade_data_audit.xlsx`)**: Audited 6,000 shipment records using Power Query—preserving text formatting on `hs_code`, standardizing text fields, and flagging `94` anomalous rows (impossible dates, non-positive weights, missing freight) while validating `5,906` clean shipments.
2. **SQL (`load_to_sqlite.py`, `02_global_supply_sql.sql`, `chippulse.db`)**: Modeled relational tables across shipments, component criticality tiers, macro indicators, and geopolitical events; used CTEs and window functions (`SUM() OVER`, `RANK()`) to measure supplier concentration and build `vw_corridor_kpis`.
3. **Python (`03_supply_volatility_python.py`, `corridor_risk_scores.csv`, `chippulse_eda_charts.png`)**: Quantified lead-time volatility via Coefficient of Variation (`CV`) and Interquartile Range (`IQR`), compared disrupted vs. normal shipments, and classified corridors by risk tier.
4. **Power BI (`04_chippulse_supply_risk.pbix`, `chippulse_dark_theme_v2.json`)**: Built a star schema with `Dim_Date` and custom DAX measures (`Total Declared Value ($)`, `Valid Shipments`, `Avg Transit Days`, `Disruption Rate %`) across a two-page dark-mode report (`Overview` and `Corridor Risk`).

## Key Findings
- **Tier 1 Supplier Concentration**: **Taiwan** ranks #1 in `Tier 1 - Critical` declared value concentration, highlighting single-origin exposure on critical inputs.
- **High-Risk Corridors**: Corridors such as `China -> Germany` and `China -> United States` stood out with high disruption rates and lead-time volatility.
- **Dispersion Beyond Averages**: Pairing mean transit days with `CV` and `IQR` separates steady corridors from volatile ones prone to sudden bottlenecks.

## Visuals
![ChipPulse EDA Charts](chippulse_eda_charts.png)
