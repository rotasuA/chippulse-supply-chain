import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# 1. Connect to our SQLite database and read the clean SQL view
conn = sqlite3.connect("chippulse.db")
df = pd.read_sql_query("SELECT * FROM vw_corridor_kpis", conn)
macro = pd.read_sql_query("SELECT * FROM fact_country_macro", conn)
conn.close()

print(f"Loaded {len(df):,} valid shipments from vw_corridor_kpis.\n")

# 2. Disruption Impact Check: Normal vs. Disrupted Shipments
shock_summary = (
    df.groupby(["transport_mode", "disruption_flag"])
    .agg(
        shipments=("shipment_id", "count"),
        median_transit_days=("transit_days", "median"),
        p90_transit_days=("transit_days", lambda x: np.percentile(x, 90)),
        median_landed_cost_kg=("landed_cost_per_kg", "median"),
    )
    .reset_index()
)
print("=== DISRUPTION IMPACT BY MODE (0 = Normal, 1 = Disrupted) ===")
print(shock_summary.to_string(index=False))

# 3. Corridor-Level Volatility & Risk Scoring
df["corridor"] = df["origin_country"] + " -> " + df["dest_country"]

corridor_stats = (
    df.groupby(["corridor", "origin_country", "dest_country"])
    .agg(
        total_shipments=("shipment_id", "count"),
        total_declared_usd=("declared_value_usd", "sum"),
        avg_transit_days=("transit_days", "mean"),
        std_transit_days=("transit_days", "std"),
        iqr_transit_days=("transit_days", lambda x: np.percentile(x, 75) - np.percentile(x, 25)),
        avg_landed_cost_kg=("landed_cost_per_kg", "mean"),
        disruption_rate_pct=("disruption_flag", lambda x: 100.0 * x.mean()),
    )
    .reset_index()
)

# Coefficient of Variation (CV) measures relative lead-time instability
corridor_stats["transit_cv"] = (
    corridor_stats["std_transit_days"] / corridor_stats["avg_transit_days"]
).round(3)

# Flag statistical anomalies (z-score > 1.2 on disruption rate or transit CV)
corridor_stats["disruption_z"] = (
    (corridor_stats["disruption_rate_pct"] - corridor_stats["disruption_rate_pct"].mean())
    / corridor_stats["disruption_rate_pct"].std()
)

def assign_risk_tier(row):
    if row["disruption_rate_pct"] >= 18.0 or row["transit_cv"] >= 0.65:
        return "High Risk - Bottleneck"
    elif row["disruption_rate_pct"] >= 10.0 or row["transit_cv"] >= 0.55:
        return "Moderate - Watch"
    return "Low Risk - Resilient"

corridor_stats["risk_tier"] = corridor_stats.apply(assign_risk_tier, axis=1)
corridor_stats = corridor_stats.sort_values(
    by=["disruption_rate_pct", "total_declared_usd"], ascending=[False, False]
)

print("\n=== TOP 10 HIGHEST-DISRUPTION CORRIDORS ===")
print(
    corridor_stats[
        [
            "corridor",
            "total_shipments",
            "avg_transit_days",
            "transit_cv",
            "disruption_rate_pct",
            "risk_tier",
        ]
    ]
    .head(10)
    .round(2)
    .to_string(index=False)
)

# 4. Export corridor risk table for Power BI & portfolio
corridor_stats.round(2).to_csv("corridor_risk_scores.csv", index=False)
print("\nSaved 'corridor_risk_scores.csv' successfully!")

# 5. Create a clean 2-panel diagnostic chart for GitHub README
sns.set_theme(style="whitegrid")
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Chart 1: Transit Days Distribution (Normal vs Disrupted) by Mode
sns.boxplot(
    data=df,
    x="transport_mode",
    y="transit_days",
    hue="disruption_flag",
    ax=axes[0],
    palette=["#2b7bba", "#d95f02"],
)
axes[0].set_title("Transit Days: Normal (0) vs. Disrupted (1) by Mode")
axes[0].set_xlabel("Transport Mode")
axes[0].set_ylabel("Transit Days")

# Chart 2: Top 8 Corridors by Disruption Rate (%)
top8 = corridor_stats.head(8)
sns.barplot(
    data=top8,
    y="corridor",
    x="disruption_rate_pct",
    hue="risk_tier",
    dodge=False,
    ax=axes[1],
    palette={"High Risk - Bottleneck": "#d95f02", "Moderate - Watch": "#f0ad4e", "Low Risk - Resilient": "#2b7bba"},
)
axes[1].set_title("Top 8 Corridors by Disruption Rate (%)")
axes[1].set_xlabel("Disrupted Shipments (%)")
axes[1].set_ylabel("")

plt.tight_layout()
plt.savefig("chippulse_eda_charts.png", dpi=150)
print("Saved 'chippulse_eda_charts.png' successfully!")