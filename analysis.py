"""
Manufacturing Production Data Analysis
Run: python analysis.py
Install: pip install pandas numpy matplotlib
"""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "manufacturing_production.csv"
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

# 1. Load data
df = pd.read_csv(DATA)
print("\n--- DATA PREVIEW ---")
print(df.head())

# 2. Basic inspection
print("\n--- DATA SHAPE ---")
print(df.shape)
print("\n--- DATA TYPES ---")
print(df.dtypes)
print("\n--- MISSING VALUES BEFORE CLEANING ---")
print(df.isnull().sum())

# 3. Clean data
df["date"] = pd.to_datetime(df["date"], errors="coerce")
numeric_cols = ["temperature_c", "vibration_mm_s"]
for col in numeric_cols:
    df[col] = df[col].fillna(df[col].median())

df = df.drop_duplicates()
df = df.dropna(subset=["date", "machine_id"])
df["rejection_rate_pct"] = (
    df["rejected_qty"] / df["produced_qty"].replace(0, pd.NA) * 100
).fillna(0).round(2)

# 4. Calculate KPIs
df["availability_pct"] = (
    df["runtime_minutes"] / df["planned_minutes"].replace(0, pd.NA) * 100
).fillna(0)
df["performance_pct"] = (
    (df["produced_qty"] * df["ideal_cycle_time_sec"]) /
    (df["runtime_minutes"] * 60).replace(0, pd.NA) * 100
).fillna(0)
df["quality_pct"] = (
    df["good_qty"] / df["produced_qty"].replace(0, pd.NA) * 100
).fillna(0)
df["oee_pct"] = (
    df["availability_pct"] * df["performance_pct"] * df["quality_pct"] / 10000
).round(2)

# Cap performance/OEE for readable KPI reporting; investigate values above 100% in real data.
df["performance_pct"] = df["performance_pct"].clip(upper=100)
df["oee_pct"] = (
    df["availability_pct"] * df["performance_pct"] * df["quality_pct"] / 10000
).round(2)

# 5. Summary tables
machine_summary = df.groupby("machine_id").agg(
    production_qty=("produced_qty", "sum"),
    good_qty=("good_qty", "sum"),
    rejected_qty=("rejected_qty", "sum"),
    downtime_hours=("downtime_minutes", lambda s: round(s.sum()/60, 2)),
    avg_temperature_c=("temperature_c", "mean"),
    avg_vibration_mm_s=("vibration_mm_s", "mean"),
    avg_oee_pct=("oee_pct", "mean")
).round(2).reset_index()

daily_summary = df.groupby("date").agg(
    production_qty=("produced_qty", "sum"),
    downtime_minutes=("downtime_minutes", "sum"),
    good_qty=("good_qty", "sum")
).reset_index()

machine_summary.to_csv(OUT/"machine_summary.csv", index=False)
daily_summary.to_csv(OUT/"daily_summary.csv", index=False)
df.to_csv(OUT/"cleaned_production_data.csv", index=False)

# 6. Charts
plt.figure(figsize=(9, 5))
plt.bar(machine_summary["machine_id"], machine_summary["production_qty"])
plt.title("Total Production by Machine")
plt.xlabel("Machine")
plt.ylabel("Produced Quantity")
plt.tight_layout()
plt.savefig(OUT/"production_by_machine.png", dpi=150)
plt.close()

plt.figure(figsize=(10, 5))
plt.plot(daily_summary["date"], daily_summary["production_qty"], marker="o")
plt.title("Daily Production Trend")
plt.xlabel("Date")
plt.ylabel("Produced Quantity")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(OUT/"daily_production_trend.png", dpi=150)
plt.close()

plt.figure(figsize=(9, 5))
plt.bar(machine_summary["machine_id"], machine_summary["downtime_hours"])
plt.title("Downtime by Machine")
plt.xlabel("Machine")
plt.ylabel("Downtime (hours)")
plt.tight_layout()
plt.savefig(OUT/"downtime_by_machine.png", dpi=150)
plt.close()

# 7. Simple written findings
best_machine = machine_summary.sort_values("production_qty", ascending=False).iloc[0]
worst_downtime = machine_summary.sort_values("downtime_hours", ascending=False).iloc[0]
with open(OUT/"key_findings.txt", "w", encoding="utf-8") as f:
    f.write("MANUFACTURING DATA ANALYSIS - KEY FINDINGS\n")
    f.write(f"Records analyzed: {len(df)}\n")
    f.write(f"Total produced quantity: {int(df['produced_qty'].sum())}\n")
    f.write(f"Total rejected quantity: {int(df['rejected_qty'].sum())}\n")
    f.write(f"Total downtime hours: {df['downtime_minutes'].sum()/60:.2f}\n")
    f.write(f"Highest production machine: {best_machine['machine_id']} ({int(best_machine['production_qty'])} units)\n")
    f.write(f"Highest downtime machine: {worst_downtime['machine_id']} ({worst_downtime['downtime_hours']:.2f} hours)\n")
    f.write("Note: Dataset is synthetic/demo data, not real factory records.\n")

print("\n--- MACHINE SUMMARY ---")
print(machine_summary.to_string(index=False))
print("\nAnalysis complete. Check the outputs folder.")
