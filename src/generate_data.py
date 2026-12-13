"""
generate_data.py
Synthetic Indian domestic flight operations dataset (calendar year 2024).

Why synthetic: Kaggle downloads were not reachable from the build environment,
so this script creates data that mirrors the structure of the US BTS
"Airline On-Time Performance" / Kaggle flight-delay datasets, adapted to
Indian airports. Airline names are FICTIONAL. Patterns (north-India winter fog,
monsoon on the west coast, evening delay build-up, hub congestion) are built in
on purpose so the analysis has realistic signals to find.

The raw file is deliberately a little "dirty" (duplicates, inconsistent text,
missing values, sentinel outliers) so the cleaning step has real work to do.

Run:  python src/generate_data.py   -> data/raw/flights_raw_2024.csv
"""
import numpy as np
import pandas as pd
from pathlib import Path

RNG = np.random.default_rng(42)
N_FLIGHTS = 110_000
OUT = Path(__file__).resolve().parents[1] / "data" / "raw" / "flights_raw_2024.csv"

# ---------------- reference data ----------------
AIRPORTS = {  # code: (city, state, region, lat, lon, congestion 0-1, fog_zone, monsoon_zone)
    "DEL": ("Delhi", "Delhi", "North", 28.56, 77.10, 1.00, 1, 0),
    "BOM": ("Mumbai", "Maharashtra", "West", 19.09, 72.87, 0.95, 0, 1),
    "BLR": ("Bengaluru", "Karnataka", "South", 13.20, 77.71, 0.80, 0, 0),
    "HYD": ("Hyderabad", "Telangana", "South", 17.24, 78.43, 0.65, 0, 0),
    "MAA": ("Chennai", "Tamil Nadu", "South", 12.99, 80.17, 0.65, 0, 0),
    "CCU": ("Kolkata", "West Bengal", "East", 22.65, 88.45, 0.60, 1, 0),
    "AMD": ("Ahmedabad", "Gujarat", "West", 23.07, 72.63, 0.45, 0, 0),
    "PNQ": ("Pune", "Maharashtra", "West", 18.58, 73.92, 0.50, 0, 1),
    "GOI": ("Goa", "Goa", "West", 15.38, 73.83, 0.40, 0, 1),
    "COK": ("Kochi", "Kerala", "South", 10.15, 76.40, 0.40, 0, 1),
    "JAI": ("Jaipur", "Rajasthan", "North", 26.82, 75.81, 0.30, 1, 0),
    "LKO": ("Lucknow", "Uttar Pradesh", "North", 26.76, 80.88, 0.35, 1, 0),
    "GAU": ("Guwahati", "Assam", "North-East", 26.11, 91.59, 0.30, 1, 0),
    "PAT": ("Patna", "Bihar", "East", 25.59, 85.09, 0.30, 1, 0),
    "IXC": ("Chandigarh", "Chandigarh", "North", 30.67, 76.79, 0.25, 1, 0),
    "VNS": ("Varanasi", "Uttar Pradesh", "North", 25.45, 82.86, 0.25, 1, 0),
    "TRV": ("Thiruvananthapuram", "Kerala", "South", 8.48, 76.92, 0.25, 0, 1),
    "SXR": ("Srinagar", "Jammu & Kashmir", "North", 33.99, 74.77, 0.25, 1, 0),
}
# airline: (carrier code, base delay propensity, cancel propensity, market share, model type)
AIRLINES = {
    "SkyBharat":   ("SB", 0.85, 0.80, 0.30, "Low-cost"),
    "AirVista":    ("AV", 1.00, 1.00, 0.20, "Full-service"),
    "IndiJet":     ("IJ", 1.25, 1.30, 0.16, "Low-cost"),
    "FlyKaveri":   ("FK", 1.10, 1.10, 0.12, "Regional"),
    "DeccanWings": ("DW", 1.40, 1.60, 0.12, "Low-cost"),
    "Nimbus Air":  ("NA", 0.95, 0.90, 0.10, "Full-service"),
}

def haversine(a, b):
    la1, lo1, la2, lo2 = map(np.radians, [AIRPORTS[a][3], AIRPORTS[a][4], AIRPORTS[b][3], AIRPORTS[b][4]])
    d = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371 * np.arcsin(np.sqrt(d))

# ---------------- routes ----------------
codes = list(AIRPORTS)
weight = np.array([AIRPORTS[c][5] for c in codes]) + 0.15
routes, rw = [], []
for o in codes:
    for d in codes:
        if o == d:
            continue
        w = weight[codes.index(o)] * weight[codes.index(d)]
        if haversine(o, d) < 250:  # too short for a flight
            continue
        routes.append((o, d)); rw.append(w)
rw = np.array(rw) / sum(rw)

# ---------------- sample flights ----------------
idx = RNG.choice(len(routes), N_FLIGHTS, p=rw)
orig = np.array([routes[i][0] for i in idx]); dest = np.array([routes[i][1] for i in idx])
al_names = list(AIRLINES)
al = RNG.choice(al_names, N_FLIGHTS, p=[AIRLINES[a][3] for a in al_names])

# dates: slightly more traffic in May-Jun (summer holidays) and Oct-Dec (festive)
days = pd.date_range("2024-01-01", "2024-12-31")
season = np.array([1.12 if d.month in (5, 6, 10, 11, 12) else 0.95 for d in days])
dow = np.array([1.08 if d.dayofweek in (4, 6) else (0.92 if d.dayofweek == 1 else 1.0) for d in days])
pdays = season * dow; pdays /= pdays.sum()
fdate = RNG.choice(days, N_FLIGHTS, p=pdays)
fdate = pd.to_datetime(fdate)

# departure hour: morning + evening banks
hours = np.arange(5, 24)
hp = np.array([3, 7, 9, 8, 6, 5, 4, 4, 4, 5, 6, 7, 8, 9, 8, 6, 4, 3, 2], float); hp /= hp.sum()
dep_hour = RNG.choice(hours, N_FLIGHTS, p=hp)
dep_min = RNG.choice(np.arange(0, 60, 5), N_FLIGHTS)
dist = np.array([haversine(o, d) for o, d in zip(orig, dest)])
block = np.round(30 + dist / 750 * 60 / 5) * 5  # minutes, rounded to 5

month = fdate.month.values; dw = fdate.dayofweek.values
fog = (np.isin(month, [12, 1])).astype(float)
fog_o = np.array([AIRPORTS[o][6] for o in orig]) * fog
mon = (np.isin(month, [6, 7, 8, 9])).astype(float)
mon_o = np.array([AIRPORTS[o][7] for o in orig]) * mon
cong_o = np.array([AIRPORTS[o][5] for o in orig])
cong_d = np.array([AIRPORTS[d][5] for d in dest])
al_prop = np.array([AIRLINES[a][1] for a in al])
al_cxl = np.array([AIRLINES[a][2] for a in al])
evening = np.clip((dep_hour - 12) / 10, 0, 1)        # delays build up through the day
early_fog = ((dep_hour <= 9) & (fog_o > 0)).astype(float)
peak_day = np.isin(dw, [4, 6]).astype(float)
festive = np.isin(month, [10, 11]).astype(float)

# ---------------- delay components (minutes) ----------------
def comp(prob, scale):
    hit = RNG.random(N_FLIGHTS) < np.clip(prob, 0, 0.95)
    return np.where(hit, RNG.gamma(1.6, scale, N_FLIGHTS), 0.0)

d_carrier = comp(0.10 * al_prop, 14 * al_prop)
d_weather = comp(0.015 + 0.30 * fog_o * (0.6 + early_fog) + 0.16 * mon_o, 28)
d_nas = comp(0.04 + 0.11 * cong_o + 0.05 * cong_d + 0.03 * peak_day, 11)
d_security = comp(0.006 + 0.004 * festive, 8)
d_late = comp(0.03 + 0.20 * evening * al_prop + 0.08 * fog + 0.05 * mon, 16)

total = d_carrier + d_weather + d_nas + d_security + d_late
# baseline noise: some flights leave early, small jitter
noise = RNG.normal(-3, 6, N_FLIGHTS)
dep_delay = np.round(total + noise)
# taxi/air time variation; airlines make up a little time en route
arr_delay = np.round(dep_delay + RNG.normal(-2, 7, N_FLIGHTS) + 0.02 * dist / 100 - np.minimum(dep_delay, 0) * 0.3)

# cancellations / diversions
p_cxl = 0.006 * al_cxl + 0.05 * fog_o * early_fog + 0.012 * mon_o + 0.002
cancelled = RNG.random(N_FLIGHTS) < p_cxl
reason = np.where(cancelled,
                  np.where(fog_o * early_fog > 0, "Weather",
                           RNG.choice(["Carrier", "Weather", "ATC/Airport", "Security"], N_FLIGHTS, p=[0.55, 0.25, 0.17, 0.03])),
                  "")
diverted = (~cancelled) & (RNG.random(N_FLIGHTS) < 0.0015 + 0.01 * (fog_o + mon_o))

sched_dep = fdate + pd.to_timedelta(dep_hour, "h") + pd.to_timedelta(dep_min, "m")
sched_arr = sched_dep + pd.to_timedelta(block, "m")
act_dep = sched_dep + pd.to_timedelta(dep_delay, "m")
act_arr = sched_arr + pd.to_timedelta(arr_delay, "m")

df = pd.DataFrame({
    "flight_date": fdate.strftime("%Y-%m-%d"),
    "airline": al,
    "flight_number": [f"{AIRLINES[a][0]}-{RNG.integers(100, 999)}" for a in al],
    "tail_number": [f"VT-{''.join(RNG.choice(list('ABCDEFGHJKLMNPRSTUWXYZ'), 3))}" for _ in range(N_FLIGHTS)],
    "origin": orig, "destination": dest,
    "sched_dep": sched_dep.strftime("%H:%M"), "actual_dep": act_dep.strftime("%H:%M"),
    "dep_delay_min": dep_delay,
    "sched_arr": sched_arr.strftime("%H:%M"), "actual_arr": act_arr.strftime("%H:%M"),
    "arr_delay_min": arr_delay,
    "distance_km": np.round(dist).astype(int),
    "cancelled": cancelled.astype(int), "cancellation_reason": reason,
    "diverted": diverted.astype(int),
    "delay_carrier": np.round(d_carrier), "delay_weather": np.round(d_weather),
    "delay_atc": np.round(d_nas), "delay_security": np.round(d_security),
    "delay_late_aircraft": np.round(d_late),
})
# cause minutes only reported when arrival delay >= 15 (BTS convention)
causes = ["delay_carrier", "delay_weather", "delay_atc", "delay_security", "delay_late_aircraft"]
df.loc[df.arr_delay_min < 15, causes] = 0
# cancelled flights have no actual times / delays
df.loc[df.cancelled == 1, ["actual_dep", "actual_arr", "dep_delay_min", "arr_delay_min"]] = np.nan
df.loc[df.cancelled == 1, causes] = np.nan
df.loc[df.diverted == 1, ["actual_arr", "arr_delay_min"]] = np.nan

# ---------------- inject realistic data-quality issues ----------------
n = len(df)
m = RNG.random(n) < 0.04                                  # inconsistent airline text
df.loc[m, "airline"] = df.loc[m, "airline"].map(lambda s: RNG.choice([s.upper(), s.lower(), f" {s} ", s.replace(" ", "")]))
m = RNG.random(n) < 0.02                                  # lowercase airport codes
df.loc[m, "origin"] = df.loc[m, "origin"].str.lower()
m = RNG.random(n) < 0.015                                 # missing tail numbers
df.loc[m, "tail_number"] = np.nan
m = (df.cancelled == 0) & (RNG.random(n) < 0.006)         # missing departure delay (recoverable from times)
df.loc[m, "dep_delay_min"] = np.nan
m = (df.cancelled == 0) & (RNG.random(n) < 0.0015)        # sentinel values from legacy system
df.loc[m, "arr_delay_min"] = 9999
df = pd.concat([df, df.sample(frac=0.006, random_state=7)], ignore_index=True)  # duplicate rows
df = df.sample(frac=1, random_state=1).reset_index(drop=True)
df.insert(0, "record_id", np.arange(1, len(df) + 1))

OUT.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT, index=False)

# airport reference table (clean) for the dimension
ap = pd.DataFrame([(k, *v[:5]) for k, v in AIRPORTS.items()],
                  columns=["airport_code", "city", "state", "region", "latitude", "longitude"])
ap.to_csv(OUT.parent / "airports.csv", index=False)
alr = pd.DataFrame([(k, v[0], v[4]) for k, v in AIRLINES.items()], columns=["airline", "carrier_code", "business_model"])
alr.to_csv(OUT.parent / "airlines.csv", index=False)
print(f"wrote {len(df):,} rows -> {OUT}")
