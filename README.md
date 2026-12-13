# ✈️ Airline Flight Delay Analysis: Python + Power BI

**Project 3 of 10 · Data Analytics Portfolio**

An end-to-end analysis of 110,000 Indian domestic flights (2024). It works out **where, when and why flights are delayed** and turns the findings into actions to raise on-time performance.

| | |
|---|---|
| **Tools** | Python (pandas, NumPy, matplotlib, seaborn, SciPy) · Power BI (Power Query, star schema, DAX) |
| **Data** | 110,660 raw rows → 110,000 clean flights · 18 airports · 6 airlines · Jan–Dec 2024 |
| **Outputs** | Executed Jupyter notebook · 8 charts · Power BI project (3 pages, 24 measures) · 13-slide deck |

---

## 1. Business problem
An airline network operations team wants to know:
1. Which airlines and airports perform worst on punctuality?
2. Which months, weekdays and hours carry the most delay?
3. How much of the delay comes from each root cause?
4. Which actions would improve **On-Time Performance (OTP)** the most?

> **Definitions:** a flight is *delayed* when it arrives **15+ minutes late** (industry standard). **OTP** = on-time flights ÷ operated flights.

## 2. Dataset
Kaggle could not be reached from the build environment, so the data is **synthetic**. It was generated with `src/generate_data.py` (fixed seed, fully reproducible) and follows the structure of the Kaggle / US BTS *Airline On-Time Performance* dataset, adapted to Indian airports.

* **Airline names are fictional:** SkyBharat, AirVista, IndiJet, FlyKaveri, DeccanWings, Nimbus Air. Airports are real IATA codes.
* Realistic effects are built in: north-India winter fog, west-coast monsoon, hub congestion at BOM/DEL, evening knock-on delays, Friday/Sunday peaks.
* Delay-cause minutes follow the BTS convention. They are only recorded when the arrival delay is 15 minutes or more.
* The raw file is **deliberately messy** so there is real cleaning to do.

**Want real data instead?** Download the Kaggle dataset *"2015 Flight Delays and Cancellations"* (US DOT). Rename its columns to match `data/raw/flights_raw_2024.csv` and rerun the notebook. The pipeline is the same.

| File | Rows | Description |
|---|---|---|
| `data/raw/flights_raw_2024.csv` | 110,660 | Raw flight records (22 columns) |
| `data/raw/airports.csv`, `airlines.csv` | 18 / 6 | Reference tables |
| `data/flights_clean_2024.csv` | 110,000 | Cleaned + engineered features |
| `data/powerbi/*.csv` | — | Star schema used by Power BI |

## 3. Actions taken

### 3.1 Data cleaning
| Issue found | Fix | Count |
|---|---|---|
| Duplicate records | `drop_duplicates()` | 660 removed |
| 25 spellings of 6 airline names (`INDIJET`, `" AirVista "`, `NimbusAir`…) | strip → lower → map to canonical names | 3,423 rows |
| Lower-case airport codes | `.str.upper()` | 2,273 |
| `9999` placeholder delays from a legacy system | replaced with NaN, then rebuilt | 179 |
| Missing delay minutes on operated flights | **rebuilt from actual − scheduled time**, including flights that cross midnight | 847 recovered |
| Missing tail numbers | filled with `UNKNOWN` | 1,662 |
| Missing delays on cancelled flights | kept as null (correct: the flight didn't operate) | — |

### 3.2 Feature engineering
`month`, `weekday`, `sched_dep_hour`, `time_of_day` (4 bands), `season` (Winter / Summer / Monsoon / Post-monsoon), `route`, `distance_band`, `operated`, `is_delayed` (15-min rule), `delay_category` (Early → 3+ hrs / Cancelled / Diverted), and `primary_cause` (the largest cause component per flight).

### 3.3 Analysis
* EDA: 8 charts in `images/`
* Statistical tests:
  * **Chi-square**, airline vs delayed: χ² = 290, p ≈ 1e-60 → airlines differ significantly
  * **Kruskal-Wallis**, delay vs time of day: H = 557, p ≈ 2e-120 → the time of day matters
  * Evening minus morning delay rate = **+6.5 pp** (95% CI 5.9–7.2 pp)

### 3.4 Power BI
* Star schema: `fact_flights` + `fact_delay_causes` + `dim_date` / `dim_airport` / `dim_airline`
* Role-playing airport dimension: origin is active, destination is **inactive** and used through `USERELATIONSHIP`
* 24 DAX measures, including OTP %, Network OTP %, OTP vs Network (pp), MoM change, Airline Rank and Est. Passenger Hours Lost
* Pages: **Overview · Airports & Routes · Time Patterns**

## 4. Results / project outcomes

| KPI | Value |
|---|---|
| On-time performance | **78.4%** |
| Flights delayed 15+ min | 23,493 |
| Average delay when late | 39 min |
| Cancellation rate | 1.03% |
| Total delay minutes | 921,384 |
| Est. passenger-hours lost (150 pax/flight, assumed) | ~2.3 million |

**Key findings**
1. **Airlines:** SkyBharat leads (80.5% OTP) and DeccanWings trails (74.1%). The 6.4-point gap is statistically significant.
2. **Root cause:** **late-arriving aircraft causes 32% of all delay minutes**, more than weather (24%), carrier (24%) or ATC/airport (20%).
3. **Time of day:** delay risk rises steadily through the day. Evening flights are delayed **26%** of the time vs **18%** at midday. Friday evening is the worst slot.
4. **Seasonality:** January (71%) and December (70%) are the worst months because of fog. June–September sits at 76–77% because of the monsoon. The rest of the year is about 82%.
5. **Fog:** at north-India airports, **morning cancellations in Dec–Jan are 7× the normal rate** (6.4% vs 0.9%). After 10 AM there is almost no effect.
6. **Airports:** BOM (24.9%) and DEL (23.9%) have the highest departure delay rates (hub congestion). Monsoon airports GOI, TRV, PNQ and COK come next. AMD, HYD and MAA perform best.

## 5. Recommendations
| # | Action | Targets | Expected effect |
|---|---|---|---|
| 1 | **Protect the first wave:** add 10–15 min turnaround buffer on evening rotations, especially for low-cost carriers | Late-aircraft delay (32% of minutes) | Biggest single lever. Stops the knock-on chain |
| 2 | **Fog playbook for Dec–Jan:** move pre-10 AM north-India departures later, roster CAT-III-qualified crews, pre-cancel early and rebook | 7× morning cancellation spike | Fewer last-minute cancellations, better passenger experience |
| 3 | **Hub slot management at BOM/DEL:** spread the 18:00–22:00 bank | ATC/airport delay | Lower departure delay at the two worst airports |
| 4 | **Monthly airline scorecards** in Power BI (OTP vs Network, rank, MoM) plus root-cause audits for DeccanWings and IndiJet | Carrier delay | Accountability and a measurable target |
| 5 | **Monsoon readiness on the west coast** (Jun–Sep): extra ground staff and buffer at GOI/COK/TRV/PNQ | Weather delay | Recovers part of the 5-point monsoon dip |

**Sizing:** a 3-point OTP improvement across the network would save about **300,000 passenger-hours a year** (on the same 150-passenger assumption).

## 6. Limitations and next steps
* The data is synthetic. The patterns are realistic by design, but the exact numbers are not real-world measurements.
* Next steps: a delay-prediction model (Project 5, Python + ML), weather API features, and aircraft-rotation tracking by tail number.

## 7. Project structure
```
Project03_Airline_Flight_Delays/
├── README.md                              ← this report
├── requirements.txt
├── data/
│   ├── raw/                               ← messy source data + reference tables
│   ├── flights_clean_2024.csv
│   └── powerbi/                           ← star-schema CSVs for Power BI
├── notebooks/flight_delay_analysis.ipynb  ← executed analysis (cleaning → EDA → stats → export)
├── src/
│   ├── generate_data.py                   ← synthetic dataset generator
│   ├── build_notebook.py                  ← builds the notebook
│   ├── build_pbip.py                      ← builds the Power BI project
│   └── build_ppt.js                       ← builds the slide deck
├── images/                                ← 8 EDA charts (PNG)
├── powerbi/
│   ├── FlightDelays.pbip                  ← open this in Power BI Desktop
│   ├── FlightDelays.SemanticModel/        ← model, Power Query, relationships, DAX
│   ├── FlightDelays.Report/               ← 3 dashboard pages
│   ├── DAX_Measures.md
│   └── POWERBI_BUILD_GUIDE.md             ← setup + manual build steps
└── presentation/Flight_Delay_Analysis_Presentation.pptx
```

## 8. How to run
```bash
pip install -r requirements.txt
python src/generate_data.py                  # optional: the data is already included
jupyter notebook notebooks/flight_delay_analysis.ipynb
```
For Power BI, follow `powerbi/POWERBI_BUILD_GUIDE.md`. The short version: copy the folder to `C:\PowerBI\Project03_Airline_Flight_Delays\` and open `FlightDelays.pbip`.

## 9. Resume bullet
> Analysed 110K domestic flights with Python and Power BI. Fixed 9K+ data-quality issues, engineered 12 features, and found that knock-on (late-aircraft) delay drives 32% of delay minutes. Built a star-schema dashboard with 24 DAX measures and proposed 5 actions targeting a 3-pt OTP gain (~300K passenger-hours a year).
