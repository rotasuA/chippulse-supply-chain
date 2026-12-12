import os
import numpy as np
import pandas as pd

# Set seed for reproducible results
rng = np.random.default_rng(42)

os.makedirs("data_raw", exist_ok=True)

# ---------------------------------------------------------
# 1. hs_components.csv (Critical Semiconductor & Supply Tiers)
# ---------------------------------------------------------
components_data = [
    ("8542.31", "Advanced Logic & AI Chips", "Tier 1 - Critical", 365, "Low"),
    ("8542.32", "Memory Modules (HBM / DRAM)", "Tier 1 - Critical", 270, "Low"),
    ("2804.69", "High-Purity Silicon Wafers", "Tier 1 - Critical", 180, "Low"),
    ("2825.90", "Gallium & Germanium Substrates", "Tier 2 - High", 240, "Very Low"),
    ("2804.29", "Specialty Neon & Noble Gases", "Tier 2 - High", 150, "Very Low"),
    ("8541.40", "Photovoltaic & Power Semis", "Tier 2 - High", 365, "Moderate"),
    ("8532.24", "MLCC Ceramic Capacitors", "Tier 3 - Essential", 540, "High"),
    ("8504.40", "Precision Power Converters", "Tier 3 - Essential", 450, "Moderate"),
]
df_components = pd.DataFrame(
    components_data,
    columns=[
        "hs_code",
        "component_name",
        "criticality_tier",
        "avg_shelf_life_days",
        "dual_sourcing_feasibility",
    ],
)
df_components.to_csv("data_raw/hs_components.csv", index=False)

# ---------------------------------------------------------
# 2. geopolitical_events.csv (Cross-Border Shocks)
# ---------------------------------------------------------
events_data = [
    ("EVT-01", "2025-02-10", "China", "Export Control", 4.5, "Tightened licensing on specialty substrate & rare mineral exports"),
    ("EVT-02", "2025-04-18", "Taiwan", "Port Congestion", 4.0, "Typhoon & berth backlog at major semiconductor export terminals"),
    ("EVT-03", "2025-07-05", "Red Sea / Suez", "Maritime Chokepoint", 5.0, "Vessel rerouting around Cape of Good Hope increasing ocean transit times"),
    ("EVT-04", "2025-09-12", "United States", "Tariff Shift", 3.8, "Updated customs duty rules on select electronics & industrial imports"),
    ("EVT-05", "2025-11-20", "South Korea", "Factory / Power Disruption", 3.5, "Grid voltage dip & fab maintenance slowdown affecting memory shipments"),
    ("EVT-06", "2026-01-15", "Germany", "Port Congestion", 3.2, "Winter rail/port bottleneck delaying European industrial & auto parts"),
]
df_events = pd.DataFrame(
    events_data,
    columns=[
        "event_id",
        "event_date",
        "country_or_corridor",
        "event_type",
        "severity_score",
        "description",
    ],
)
df_events.to_csv("data_raw/geopolitical_events.csv", index=False)

# ---------------------------------------------------------
# 3. country_risk_macro.csv (Monthly Country Indicators)
# ---------------------------------------------------------
countries = ["Taiwan", "South Korea", "China", "Japan", "India", "Germany", "United States", "Vietnam"]
months = pd.date_range("2025-01-01", "2026-06-01", freq="MS")

base_fx = {
    "Taiwan": 32.0,
    "South Korea": 1350.0,
    "China": 7.2,
    "Japan": 152.0,
    "India": 84.0,
    "Germany": 0.92,
    "United States": 1.0,
    "Vietnam": 25200.0,
}

macro_rows = []
for m in months:
    ym = m.strftime("%Y-%m")
    for c in countries:
        exp_idx = np.clip(rng.normal(35, 8), 10, 95)
        port_idx = np.clip(rng.normal(40, 10), 12, 98)
        energy_idx = np.clip(rng.normal(105, 12), 75, 165)

        # Inject realistic shock patterns tied to events
        if c == "China" and ym >= "2025-02":
            exp_idx = np.clip(exp_idx + 32, 10, 99)
        if c == "Taiwan" and "2025-04" <= ym <= "2025-06":
            port_idx = np.clip(port_idx + 35, 10, 99)
        if c == "South Korea" and "2025-11" <= ym <= "2026-01":
            energy_idx = np.clip(energy_idx + 24, 75, 180)
        if c == "Germany" and "2026-01" <= ym <= "2026-03":
            port_idx = np.clip(port_idx + 22, 10, 99)

        fx_rate = round(base_fx[c] * (1 + rng.normal(0, 0.025)), 4)
        macro_rows.append([
            c,
            ym,
            round(float(exp_idx), 1),
            round(float(port_idx), 1),
            fx_rate,
            round(float(energy_idx), 1),
        ])

df_macro = pd.DataFrame(
    macro_rows,
    columns=[
        "country",
        "year_month",
        "export_restriction_index",
        "port_congestion_index",
        "fx_rate_to_usd",
        "energy_cost_index",
    ],
)
df_macro.to_csv("data_raw/country_risk_macro.csv", index=False)

# ---------------------------------------------------------
# 4. trade_shipments.csv (6,000 Cross-Border Shipments)
# ---------------------------------------------------------
n_shipments = 6000
origins = ["Taiwan", "South Korea", "China", "Japan", "Germany", "Vietnam", "India"]
origin_weights = [0.26, 0.20, 0.22, 0.12, 0.08, 0.07, 0.05]

destinations = ["United States", "Germany", "India", "Japan", "South Korea", "Taiwan"]
dest_weights = [0.34, 0.20, 0.16, 0.12, 0.10, 0.08]

ports_by_country = {
    "Taiwan": ["Kaohsiung", "Keelung", "Taichung"],
    "South Korea": ["Busan", "Incheon"],
    "China": ["Shanghai", "Shenzhen", "Ningbo"],
    "Japan": ["Tokyo", "Yokohama", "Nagoya"],
    "Germany": ["Hamburg", "Rotterdam-Hub-DE", "Frankfurt-Air"],
    "Vietnam": ["Ho Chi Minh", "Hai Phong"],
    "India": ["Nhava Sheva (Mumbai)", "Chennai", "Bengaluru-Air"],
    "United States": ["Los Angeles", "Long Beach", "San Francisco-Air", "Newark"],
}

transport_modes = ["Ocean", "Air", "Rail/Road"]
mode_weights = [0.62, 0.26, 0.12]

hs_codes = df_components["hs_code"].tolist()
hs_weights = [0.22, 0.18, 0.16, 0.10, 0.08, 0.10, 0.10, 0.06]

start_date = pd.Timestamp("2025-01-01")
end_date = pd.Timestamp("2026-06-30")
total_days = (end_date - start_date).days

shipment_rows = []
for i in range(1, n_shipments + 1):
    ship_id = f"SHP-{i:06d}"
    orig = str(rng.choice(origins, p=origin_weights))
    dest = str(rng.choice(destinations, p=dest_weights))
    if dest == orig:
        dest = "United States" if orig != "United States" else "Germany"

    orig_port = str(rng.choice(ports_by_country[orig]))
    dest_port = str(rng.choice(ports_by_country[dest]))
    hs = str(rng.choice(hs_codes, p=hs_weights))
    mode = str(rng.choice(transport_modes, p=mode_weights))

    ship_dt = start_date + pd.Timedelta(days=int(rng.integers(0, total_days)))
    ym = ship_dt.strftime("%Y-%m")

    # Base transit days by mode
    if mode == "Air":
        base_days = rng.normal(4.5, 1.5)
        cost_per_kg_freight = rng.uniform(5.5, 12.0)
    elif mode == "Ocean":
        base_days = rng.normal(24.0, 5.5)
        cost_per_kg_freight = rng.uniform(0.6, 2.2)
    else:
        base_days = rng.normal(12.0, 3.5)
        cost_per_kg_freight = rng.uniform(1.5, 4.0)

    disruption_flag = 0
    delay_add = 0.0
    cost_mult = 1.0

    # Inject realistic shock impacts
    if mode == "Ocean" and "2025-07" <= ym <= "2025-11" and orig in ["China", "Taiwan", "India", "Vietnam"] and dest in ["United States", "Germany"]:
        delay_add += rng.uniform(7.0, 16.0)
        cost_mult *= rng.uniform(1.25, 1.65)
        disruption_flag = 1

    if orig == "Taiwan" and "2025-04" <= ym <= "2025-06":
        delay_add += rng.uniform(5.0, 12.0)
        disruption_flag = 1

    if orig == "China" and hs in ["2825.90", "2804.29"] and ym >= "2025-02":
        cost_mult *= rng.uniform(1.20, 1.55)
        delay_add += rng.uniform(2.0, 7.0)
        disruption_flag = 1

    if orig == "Germany" and "2026-01" <= ym <= "2026-03":
        delay_add += rng.uniform(4.0, 9.0)
        disruption_flag = 1

    transit_days = max(1, int(round(base_days + delay_add + rng.normal(0, 1.2))))
    arrival_dt = ship_dt + pd.Timedelta(days=transit_days)

    weight_kg = round(float(np.exp(rng.normal(6.2, 1.1))), 2)  # skewed realistic cargo weights
    if hs in ["8542.31", "8542.32"]:
        val_per_kg = rng.uniform(280.0, 1400.0)
    elif hs in ["2804.69", "2825.90", "2804.29"]:
        val_per_kg = rng.uniform(90.0, 650.0)
    else:
        val_per_kg = rng.uniform(25.0, 220.0)

    declared_val = round(float(weight_kg * val_per_kg * cost_mult), 2)
    tariff_rate = rng.uniform(0.02, 0.12)
    if dest == "United States" and orig == "China" and ym >= "2025-09":
        tariff_rate += rng.uniform(0.08, 0.18)

    tariff_usd = round(float(declared_val * tariff_rate), 2)
    freight_usd = round(float(weight_kg * cost_per_kg_freight * cost_mult), 2)

    # Add messy formatting & intentional dirty rows for Excel/SQL cleaning practice
    orig_out = f"  {orig} " if i % 47 == 0 else orig
    mode_out = mode.lower() if i % 53 == 0 else mode
    ship_str = ship_dt.strftime("%Y-%m-%d")
    arr_str = arrival_dt.strftime("%Y-%m-%d")

    if i % 120 == 0:
        arr_str = (ship_dt - pd.Timedelta(days=2)).strftime("%Y-%m-%d")  # arrival before ship
    if i % 150 == 0:
        weight_kg = -abs(weight_kg)  # negative weight
    if i % 180 == 0:
        freight_usd = np.nan  # missing freight cost

    shipment_rows.append([
        ship_id,
        orig_out,
        dest,
        orig_port,
        dest_port,
        hs,
        ship_str,
        arr_str,
        mode_out,
        weight_kg,
        declared_val,
        tariff_usd,
        freight_usd,
        disruption_flag,
    ])

df_shipments = pd.DataFrame(
    shipment_rows,
    columns=[
        "shipment_id",
        "origin_country",
        "dest_country",
        "origin_port",
        "dest_port",
        "hs_code",
        "ship_date",
        "arrival_date",
        "transport_mode",
        "weight_kg",
        "declared_value_usd",
        "tariff_usd",
        "freight_cost_usd",
        "disruption_flag",
    ],
)
df_shipments.to_csv("data_raw/trade_shipments.csv", index=False)
print("Generated all 4 datasets in 'data_raw/' successfully!")