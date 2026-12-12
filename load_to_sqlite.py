import sqlite3
import pandas as pd

conn = sqlite3.connect("chippulse.db")

shipments = pd.read_csv("data_raw/trade_shipments.csv")
# Clean whitespace & casing just like our Excel Power Query step, and keep hs_code as string
shipments["origin_country"] = shipments["origin_country"].astype(str).str.strip()
shipments["transport_mode"] = shipments["transport_mode"].astype(str).str.strip().str.title()
shipments["hs_code"] = shipments["hs_code"].astype(str).str.strip()

# Flag obvious bad rows while keeping raw records for transparency
shipments["is_valid_shipment"] = (
    (pd.to_datetime(shipments["arrival_date"]) >= pd.to_datetime(shipments["ship_date"]))
    & (shipments["weight_kg"] > 0)
    & (shipments["freight_cost_usd"].notna())
).astype(int)

components = pd.read_csv("data_raw/hs_components.csv")
components["hs_code"] = components["hs_code"].astype(str).str.strip()

macro = pd.read_csv("data_raw/country_risk_macro.csv")
events = pd.read_csv("data_raw/geopolitical_events.csv")

shipments.to_sql("fact_shipments", conn, if_exists="replace", index=False)
components.to_sql("dim_components", conn, if_exists="replace", index=False)
macro.to_sql("fact_country_macro", conn, if_exists="replace", index=False)
events.to_sql("dim_events", conn, if_exists="replace", index=False)

conn.commit()
conn.close()
print("Loaded all 4 tables into chippulse.db!")