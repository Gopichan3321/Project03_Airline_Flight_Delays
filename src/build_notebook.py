"""Builds notebooks/flight_delay_analysis.ipynb (then executed with nbconvert)."""
import nbformat as nbf
from pathlib import Path

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))

md("""
# ✈️ Airline Flight Delay Analysis — Python + Power BI
**Project 3 of 10 · Data Analytics Portfolio**

**Business question:** Why are flights delayed, where and when is it worst, and what can airlines and airports do about it?

**Workflow:** Raw data ➜ Data quality audit ➜ Cleaning ➜ Feature engineering ➜ EDA ➜ Statistical tests ➜ Power BI star-schema export

**Dataset:** 110K+ synthetic Indian domestic flights for 2024 (18 airports, 6 fictional airlines). Generated with `src/generate_data.py`, with the same structure as the Kaggle / US BTS on-time performance data.

> **Delayed flight** = arrived 15+ minutes late (industry standard). **OTP** (On-Time Performance) = % of operated flights that are *not* delayed.
""")

code("""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from pathlib import Path

BASE = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
RAW, OUT, IMG = BASE / "data/raw", BASE / "data/powerbi", BASE / "images"
OUT.mkdir(parents=True, exist_ok=True); IMG.mkdir(exist_ok=True)

sns.set_theme(style="whitegrid", font_scale=1.0)
PRIMARY, ACCENT, GREY = "#1F4E79", "#E07A1F", "#9AA5B1"
pd.set_option("display.max_columns", 30)

raw = pd.read_csv(RAW / "flights_raw_2024.csv")
airports = pd.read_csv(RAW / "airports.csv")
airlines = pd.read_csv(RAW / "airlines.csv")
print(f"Raw shape: {raw.shape}")
raw.head()
""")

md("## 1. Data quality audit")
code("""
audit = pd.DataFrame({
    "dtype": raw.dtypes.astype(str),
    "missing": raw.isna().sum(),
    "missing_%": (raw.isna().mean() * 100).round(2),
    "unique": raw.nunique(),
})
print("Exact duplicate rows (ignoring record_id):", raw.drop(columns="record_id").duplicated().sum())
print("Airline spellings found:", sorted(raw.airline.unique()))
print("Lower-case origin codes:", (raw.origin.str.islower()).sum())
print("Sentinel 9999 in arr_delay_min:", (raw.arr_delay_min == 9999).sum())
audit
""")
md("""
**Findings:** duplicate records, 20+ spellings for 6 airlines, lower-case airport codes, `9999` placeholder values from a legacy system, and missing `dep_delay_min` on some flights that did operate. Missing delays on **cancelled** flights are expected and are kept as they are.
""")

md("## 2. Data cleaning")
code("""
df = raw.drop(columns="record_id").drop_duplicates().copy()
print("After removing duplicates:", len(df))

# 2a. standardise text
canon = {a.lower().replace(" ", ""): a for a in airlines.airline}
df["airline"] = df["airline"].str.strip().str.lower().str.replace(" ", "").map(canon)
df["origin"] = df["origin"].str.upper().str.strip()
df["destination"] = df["destination"].str.upper().str.strip()
assert df.airline.notna().all(), "unmapped airline"

# 2b. sentinel -> NaN, then rebuild from the time columns where possible
df["arr_delay_min"] = df["arr_delay_min"].replace(9999, np.nan)

def minutes_diff(actual, sched):
    a = pd.to_datetime(actual, format="%H:%M", errors="coerce")
    s = pd.to_datetime(sched, format="%H:%M", errors="coerce")
    d = (a - s).dt.total_seconds() / 60
    return ((d + 720) % 1440) - 720          # handle flights crossing midnight

for delay, act, sch in [("dep_delay_min", "actual_dep", "sched_dep"), ("arr_delay_min", "actual_arr", "sched_arr")]:
    fix = df[delay].isna() & df[act].notna()
    df.loc[fix, delay] = minutes_diff(df.loc[fix, act], df.loc[fix, sch])
    print(f"Recovered {fix.sum()} missing values in {delay}")

df["tail_number"] = df["tail_number"].fillna("UNKNOWN")
df["cancellation_reason"] = df["cancellation_reason"].fillna("Not Cancelled")
df["flight_date"] = pd.to_datetime(df["flight_date"])
print("Remaining nulls in delay columns on operated, non-diverted flights:",
      df.loc[(df.cancelled == 0) & (df.diverted == 0), ["dep_delay_min", "arr_delay_min"]].isna().sum().sum())
""")

md("## 3. Feature engineering")
code("""
df["month_num"] = df.flight_date.dt.month
df["month"] = df.flight_date.dt.strftime("%b")
df["weekday"] = df.flight_date.dt.day_name()
df["sched_dep_hour"] = pd.to_datetime(df.sched_dep, format="%H:%M").dt.hour
df["time_of_day"] = pd.cut(df.sched_dep_hour, [0, 9, 13, 18, 24], right=False,
                           labels=["Morning (05-09)", "Midday (09-13)", "Afternoon (13-18)", "Evening (18-24)"])
df["season"] = df.month_num.map(lambda m: "Winter (Dec-Feb)" if m in (12, 1, 2) else
                                 "Summer (Mar-May)" if m in (3, 4, 5) else
                                 "Monsoon (Jun-Sep)" if m in (6, 7, 8, 9) else "Post-monsoon (Oct-Nov)")
df["route"] = df.origin + "-" + df.destination
df["distance_band"] = pd.cut(df.distance_km, [0, 750, 1500, 5000], labels=["Short (<750 km)", "Medium (750-1500 km)", "Long (>1500 km)"])
df["operated"] = ((df.cancelled == 0) & (df.diverted == 0)).astype(int)
df["is_delayed"] = np.where(df.operated == 1, (df.arr_delay_min >= 15).astype(int), np.nan)
df["delay_category"] = np.select(
    [df.cancelled == 1, df.diverted == 1, df.arr_delay_min < 0, df.arr_delay_min < 15, df.arr_delay_min < 60, df.arr_delay_min < 180],
    ["Cancelled", "Diverted", "Early", "On Time", "Delayed 15-59 min", "Delayed 1-3 hrs"], default="Delayed 3+ hrs")

causes = {"delay_carrier": "Carrier", "delay_weather": "Weather", "delay_atc": "ATC / Airport",
          "delay_security": "Security", "delay_late_aircraft": "Late-arriving Aircraft"}
cm = df[list(causes)].fillna(0)
df["primary_cause"] = np.where(cm.sum(axis=1) > 0, cm.idxmax(axis=1).map(causes), "None")
df.loc[df.cancelled == 1, "primary_cause"] = "Cancelled"
df.insert(0, "flight_id", np.arange(1, len(df) + 1))
df[["flight_date", "airline", "route", "time_of_day", "arr_delay_min", "is_delayed", "delay_category", "primary_cause"]].head()
""")

md("## 4. Exploratory data analysis")
code("""
op = df[df.operated == 1]
kpi = {
    "Total flights": len(df),
    "On-time performance (OTP)": f"{1 - op.is_delayed.mean():.1%}",
    "Avg arrival delay (delayed flights)": f"{op.loc[op.is_delayed == 1, 'arr_delay_min'].mean():.0f} min",
    "Cancellation rate": f"{df.cancelled.mean():.2%}",
    "Total delay minutes": f"{op.loc[op.is_delayed == 1, 'arr_delay_min'].sum():,.0f}",
}
pd.Series(kpi, name="value").to_frame()
""")

code("""
def save(fig, name):
    fig.tight_layout(); fig.savefig(IMG / f"{name}.png", dpi=150); plt.show()

# 4.1 OTP by airline
otp_air = (1 - op.groupby("airline").is_delayed.mean()).sort_values()
fig, ax = plt.subplots(figsize=(8, 4))
bars = ax.barh(otp_air.index, otp_air.values * 100, color=[ACCENT if v == otp_air.min() else PRIMARY for v in otp_air])
ax.bar_label(bars, fmt="%.1f%%", padding=3); ax.set_xlim(60, 90)
ax.set_title("On-time performance by airline (2024)", loc="left", fontweight="bold"); ax.set_xlabel("OTP %")
save(fig, "01_otp_by_airline")
""")

code("""
# 4.2 Monthly trend: OTP and cancellations
mth = df.groupby("month_num").agg(otp=("is_delayed", lambda s: 1 - s.mean()), cxl=("cancelled", "mean"))
fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(mth.index, mth.otp * 100, marker="o", color=PRIMARY, lw=2.5, label="OTP %")
ax.set_xticks(range(1, 13), ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"])
ax.set_ylabel("OTP % (line)"); ax.set_ylim(60, 90)
ax2 = ax.twinx(); ax2.bar(mth.index, mth.cxl * 100, alpha=0.3, color=ACCENT, label="Cancellation %"); ax2.set_ylabel("Cancellation % (bars)"); ax2.grid(False)
ax.set_zorder(ax2.get_zorder() + 1); ax.patch.set_visible(False)
ax.axvspan(0.5, 1.5, color=GREY, alpha=0.15); ax.axvspan(11.5, 12.5, color=GREY, alpha=0.15)
ax.axvspan(5.5, 9.5, color="#7FB3D5", alpha=0.12)
ax.text(1, 62, "Fog", ha="center"); ax.text(12, 62, "Fog", ha="center"); ax.text(7.5, 62, "Monsoon", ha="center")
ax.set_title("Monthly OTP vs cancellation rate", loc="left", fontweight="bold")
save(fig, "02_monthly_trend")
""")

code("""
# 4.3 Delay rate by departure hour: delays build up through the day
hr = op.groupby("sched_dep_hour").agg(delay_rate=("is_delayed", "mean"), flights=("flight_id", "count"))
fig, ax = plt.subplots(figsize=(9, 4))
ax.bar(hr.index, hr.delay_rate * 100, color=[ACCENT if h >= 18 else PRIMARY for h in hr.index])
ax.set_xlabel("Scheduled departure hour"); ax.set_ylabel("% flights delayed")
ax.set_title("Delays build up through the day (late-arriving aircraft knock-on effect)", loc="left", fontweight="bold")
save(fig, "03_delay_by_hour")
""")

code("""
# 4.4 Root cause share of delay minutes
cause_min = op[list(causes)].sum().rename(causes).sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(7, 4))
bars = ax.bar(cause_min.index, cause_min / cause_min.sum() * 100, color=[PRIMARY, ACCENT, GREY, "#5DA5DA", "#B2B2B2"])
ax.bar_label(bars, fmt="%.1f%%"); ax.set_ylabel("% of total delay minutes"); ax.set_ylim(0, cause_min.max() / cause_min.sum() * 115)
ax.set_title("What causes the delay minutes?", loc="left", fontweight="bold"); plt.xticks(rotation=15)
save(fig, "04_delay_causes")
cause_min
""")

code("""
# 4.5 Airport league table (departures)
ap = op.groupby("origin").agg(flights=("flight_id", "count"), delay_rate=("is_delayed", "mean"),
                              avg_delay=("arr_delay_min", "mean")).sort_values("delay_rate", ascending=False)
fig, ax = plt.subplots(figsize=(9, 4.5))
sns.barplot(x=ap.index, y=ap.delay_rate * 100, color=PRIMARY, ax=ax)
ax.set_ylabel("% departures delayed"); ax.set_xlabel("Origin airport")
ax.set_title("Delay rate by origin airport", loc="left", fontweight="bold")
save(fig, "05_delay_by_airport")
ap.head(8).style.format({"delay_rate": "{:.1%}", "avg_delay": "{:.1f}"})
""")

code("""
# 4.6 Heatmap: weekday x time of day
order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
hm = op.pivot_table(index="weekday", columns="time_of_day", values="is_delayed", aggfunc="mean", observed=True).reindex(order) * 100
fig, ax = plt.subplots(figsize=(8, 4.5))
sns.heatmap(hm, annot=True, fmt=".1f", cmap="Blues", cbar_kws={"label": "% delayed"}, ax=ax)
ax.set_title("Delay rate (%) by weekday and time of day", loc="left", fontweight="bold"); ax.set_xlabel(""); ax.set_ylabel(""); ax.set_xticklabels([t.get_text().replace(" (", "\\n(") for t in ax.get_xticklabels()], rotation=0)
save(fig, "06_heatmap_weekday_time")
""")

code("""
# 4.7 Fog effect: north-India airports, winter mornings
north_fog = ["DEL","LKO","JAI","PAT","VNS","IXC","SXR","CCU","GAU"]
w = df[df.origin.isin(north_fog)].copy()
w["period"] = np.where(w.month_num.isin([12, 1]), "Dec-Jan", "Rest of year")
w["slot"] = np.where(w.sched_dep_hour < 10, "Before 10 AM", "After 10 AM")
fog_tbl = w.groupby(["period", "slot"]).agg(delay_rate=("is_delayed", "mean"), cancel_rate=("cancelled", "mean")).round(3)
fig, ax = plt.subplots(figsize=(7, 4))
fog_tbl["cancel_rate"].mul(100).unstack().plot(kind="bar", ax=ax, color=[GREY, ACCENT], rot=0)
ax.set_ylabel("Cancellation %"); ax.set_xlabel("")
ax.set_title("North-India fog: winter-morning cancellations spike", loc="left", fontweight="bold")
save(fig, "07_fog_effect")
fog_tbl
""")

code("""
# 4.8 Distribution of arrival delays
fig, ax = plt.subplots(figsize=(8, 4))
sns.histplot(op.arr_delay_min.clip(-30, 240), bins=54, color=PRIMARY, ax=ax)
ax.axvline(15, color=ACCENT, ls="--"); ax.text(18, ax.get_ylim()[1] * 0.9, "15-min threshold", color=ACCENT)
ax.set_xlabel("Arrival delay (min, clipped at 240)")
ax.set_title("Most flights arrive close to schedule, but there is a long tail of big delays", loc="left", fontweight="bold")
save(fig, "08_delay_distribution")
print(op.arr_delay_min.describe(percentiles=[.5, .75, .9, .95, .99]).round(1))
""")

md("## 5. Statistical tests")
code("""
# H0: delay rate does not depend on airline  (chi-square test of independence)
ct = pd.crosstab(op.airline, op.is_delayed)
chi2, p, dof, _ = stats.chi2_contingency(ct)
print(f"Airline vs delayed -> chi2={chi2:.1f}, dof={dof}, p={p:.2e}")

# H0: arrival delay is the same across times of day  (Kruskal-Wallis, delays are skewed)
groups = [g.arr_delay_min.values for _, g in op.groupby("time_of_day", observed=True)]
h, p2 = stats.kruskal(*groups)
print(f"Time of day vs arrival delay -> H={h:.1f}, p={p2:.2e}")

# Effect size: evening vs morning delay rate, with 95% CI
eve = op[op.time_of_day == "Evening (18-24)"].is_delayed; mor = op[op.time_of_day == "Morning (05-09)"].is_delayed
diff = eve.mean() - mor.mean(); se = np.sqrt(eve.var() / len(eve) + mor.var() / len(mor))
print(f"Evening minus morning delay rate = {diff:.1%} (95% CI {diff - 1.96*se:.1%} to {diff + 1.96*se:.1%})")
""")
md("Both p-values are far below 0.05, so the airline and the time-of-day differences are statistically significant, not random noise.")

md("## 6. Key insights")
code("""
worst_air, best_air = otp_air.idxmin(), otp_air.idxmax()
late_share = cause_min["Late-arriving Aircraft"] / cause_min.sum()
fog_x = fog_tbl.loc[("Dec-Jan", "Before 10 AM"), "cancel_rate"] / fog_tbl.loc[("Rest of year", "Before 10 AM"), "cancel_rate"]
top_ap = ap.index[0]
insights = [
    f"Network OTP is {1 - op.is_delayed.mean():.1%}; {best_air} leads ({otp_air.max():.1%}) and {worst_air} trails ({otp_air.min():.1%}).",
    f"Late-arriving aircraft causes {late_share:.0%} of delay minutes: one late flight delays the next ones that use the same aircraft.",
    f"Evening departures are delayed {eve.mean():.0%} of the time vs {mor.mean():.0%} in the morning.",
    f"North-India winter-morning cancellations are {fog_x:.0f}x the rest-of-year rate (fog).",
    f"{top_ap} has the highest departure delay rate ({ap.delay_rate.iloc[0]:.1%}); hub congestion drives ATC/airport delays.",
    f"Dec and Jan are the worst months; Jun-Sep monsoon is the second weak period.",
]
for i, s in enumerate(insights, 1): print(f"{i}. {s}")
""")

md("## 7. Export star schema for Power BI")
code("""
fact = df[["flight_id", "flight_date", "airline", "flight_number", "origin", "destination", "route",
           "sched_dep_hour", "time_of_day", "dep_delay_min", "arr_delay_min", "distance_km", "distance_band",
           "cancelled", "cancellation_reason", "diverted", "operated", "is_delayed", "delay_category", "primary_cause"]].copy()
fact["flight_date"] = fact.flight_date.dt.strftime("%Y-%m-%d")
fact["is_delayed"] = fact.is_delayed.astype("Int64")   # nullable int: blank for cancelled/diverted
# sort-order helper columns so Power BI shows categories in a logical order
fact["time_of_day_order"] = fact.time_of_day.cat.codes + 1
fact["distance_band_order"] = fact.distance_band.cat.codes + 1
fact["time_of_day"] = fact.time_of_day.astype(str); fact["distance_band"] = fact.distance_band.astype(str)
cat_order = ["Early", "On Time", "Delayed 15-59 min", "Delayed 1-3 hrs", "Delayed 3+ hrs", "Diverted", "Cancelled"]
fact["delay_category_order"] = fact.delay_category.map({c: i + 1 for i, c in enumerate(cat_order)})
fact.to_csv(OUT / "fact_flights.csv", index=False)

causes_long = (df.loc[df.operated == 1, ["flight_id"] + list(causes)].melt(id_vars="flight_id", var_name="cause", value_name="delay_minutes"))
causes_long = causes_long[causes_long.delay_minutes > 0]
causes_long["cause"] = causes_long.cause.map(causes)
causes_long.to_csv(OUT / "fact_delay_causes.csv", index=False)

dates = pd.DataFrame({"date": pd.date_range("2024-01-01", "2024-12-31")})
dates = dates.assign(year=dates.date.dt.year, month_num=dates.date.dt.month, month=dates.date.dt.strftime("%b"),
                     quarter="Q" + dates.date.dt.quarter.astype(str), weekday=dates.date.dt.day_name(),
                     weekday_num=dates.date.dt.dayofweek + 1, is_weekend=(dates.date.dt.dayofweek >= 5).astype(int),
                     season=dates.date.dt.month.map(lambda m: "Winter (Dec-Feb)" if m in (12, 1, 2) else "Summer (Mar-May)" if m in (3, 4, 5) else "Monsoon (Jun-Sep)" if m in (6, 7, 8, 9) else "Post-monsoon (Oct-Nov)"))
dates["date"] = dates.date.dt.strftime("%Y-%m-%d")
dates.to_csv(OUT / "dim_date.csv", index=False)
airports.to_csv(OUT / "dim_airport.csv", index=False)
airlines.to_csv(OUT / "dim_airline.csv", index=False)
df.to_csv(BASE / "data/flights_clean_2024.csv", index=False)

for f in sorted(OUT.glob("*.csv")):
    print(f"{f.name:25s} {sum(1 for _ in open(f)) - 1:>8,} rows")
""")
md("""
**Next:** open `powerbi/FlightDelays.pbip` in Power BI Desktop. The model loads these CSVs: one fact table, three dimensions, and a delay-causes bridge, with 15+ DAX measures.
""")

nb = nbf.v4.new_notebook(); nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
Path(__file__).resolve().parents[1].joinpath("notebooks/flight_delay_analysis.ipynb").write_text(nbf.writes(nb))
print("notebook written")
