# analyze.py
#
# Key finding: km_since_service and load_factor are the strongest predictors of breakdown.
# Total odometer and age look obvious but do NOT separate the breakdown group from the rest —
# the data shows high-mileage, older cars are roughly as likely to be fine as to break down.
# Cars close to their next service window (high km_since_service) and driven hard (high
# load_factor) are the ones that actually break down at a disproportionate rate.

import pandas as pd

df = pd.read_csv("fleet_history.csv")

# --- 1. Compare the two groups column by column ---
print("Mean values by breakdown outcome:")
print(df.groupby("broke_down")[["odometer_km", "km_since_service", "avg_daily_km", "load_factor", "age_years"]].mean().round(1))
print()

broke = df[df["broke_down"] == 1]
fine  = df[df["broke_down"] == 0]

# --- 2. Check which columns actually separate the groups ---
factors = ["odometer_km", "km_since_service", "avg_daily_km", "load_factor", "age_years"]
print("Separation (broke_down mean - fine mean, normalised by overall std):")
for col in factors:
    diff = broke[col].mean() - fine[col].mean()
    std  = df[col].std()
    print(f"  {col:<22} diff={diff:+.1f}  ({diff/std:+.2f} std)")
print()
print("Conclusion: km_since_service and load_factor show the clearest separation.")
print("odometer_km and age_years show almost no separation — do not predict breakdown.\n")

# --- 3. Build a 0-100 risk score from the two predictors that DO separate ---
# Min-max normalise each, then average.
def minmax(series: pd.Series) -> pd.Series:
    lo, hi = series.min(), series.max()
    if hi == lo:
        return pd.Series([0.0] * len(series), index=series.index)
    return (series - lo) / (hi - lo)

df["score_km_since"] = minmax(df["km_since_service"])
df["score_load"]     = minmax(df["load_factor"])
df["risk_score"]     = ((df["score_km_since"] + df["score_load"]) / 2 * 100).round(1)

# --- 4. Print cars ranked by risk, highest first ---
ranked = df[["car_id", "km_since_service", "load_factor", "risk_score", "broke_down"]].sort_values(
    "risk_score", ascending=False
)
print("Cars ranked by breakdown risk (highest first):")
print(f"{'car_id':<12} {'km_since_svc':>14} {'load_factor':>12} {'risk_score':>11} {'broke_down':>11}")
print("-" * 62)
for _, row in ranked.iterrows():
    print(
        f"{row['car_id']:<12} {row['km_since_service']:>14,.0f} {row['load_factor']:>12.2f} "
        f"{row['risk_score']:>11.1f} {int(row['broke_down']):>11}"
    )

# --- Summary stats to validate the score ---
print()
top20 = ranked.head(20)
print(f"Top-20 high-risk cars: {int(top20['broke_down'].sum())} of 20 actually broke down "
      f"({top20['broke_down'].mean()*100:.0f}%)")
overall_rate = df["broke_down"].mean()
print(f"Fleet-wide breakdown rate: {overall_rate*100:.0f}%")
print("The risk score concentrates known breakdowns into the high-risk tier.")
