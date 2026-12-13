# Power BI Build Guide: Flight Delay Dashboard

There are two ways to get the dashboard. **Option A** is fastest. **Option B** is the manual way, and it's also a good practice exercise for interviews.

---

## Option A: Open the ready-made PBIP project (about 5 minutes)

**Requirements:** Power BI Desktop (2024 or newer). Then go to *File → Options → Preview features* and tick **Power BI Project (.pbip) save option** (newer versions have this on by default).

1. Copy the whole project folder to `C:\PowerBI\Project03_Airline_Flight_Delays\`.
   With this exact path, the data loads without any change.
2. Double-click `powerbi\FlightDelays.pbip`.
3. If you used a different folder:
   *Home → Transform data → Edit parameters → **DataFolder*** → paste the full path of `data\powerbi\` **with a trailing backslash** (for example `D:\Projects\P3\data\powerbi\`) → OK → **Apply changes**.
4. Click **Refresh**. You should see 110,000 flights and an OTP of about 78.4%.
5. To get a single file, use *File → Save as → .pbix*.

**What's inside the project**

| Part | Details |
|---|---|
| Tables | `fact_flights` (110K rows), `fact_delay_causes` (27.8K rows), `dim_date`, `dim_airport`, `dim_airline`, `_Measures` |
| Relationships | Star schema. Date, airline and origin airport are active. Destination → airport is **inactive** and is turned on in DAX with `USERELATIONSHIP` |
| Measures | 24 DAX measures in 5 display folders (see `DAX_Measures.md`) |
| Pages | Overview · Airports & Routes · Time Patterns |
| Sorting | Month, weekday, time of day and delay category use sort-by columns, so they appear in logical order and not A–Z |

> **If the PBIP won't open:** this project was generated as text files outside Power BI Desktop and could not be test-opened there. If Desktop reports an error in the report layout, use Option B. The data model part is standard, and Option B takes about 20 minutes.

---

## Option B: Build it yourself (about 20 minutes)

### 1. Load the data
*Get data → Text/CSV* → load all 5 files from `data\powerbi\`.
In Power Query, check these types: `flight_date` and `date` → **Date**; `is_delayed`, `cancelled`, `operated` → **Whole number**; delay minutes → **Decimal**.

### 2. Model view: relationships
| From (many) | To (one) | Active |
|---|---|---|
| fact_flights[flight_date] | dim_date[date] | ✅ |
| fact_flights[airline] | dim_airline[airline] | ✅ |
| fact_flights[origin] | dim_airport[airport_code] | ✅ |
| fact_flights[destination] | dim_airport[airport_code] | ❌ (inactive) |
| fact_delay_causes[flight_id] | fact_flights[flight_id] | ✅ |

Next steps:
* Mark `dim_date` as a date table: *Table tools → Mark as date table → date*.
* Sort by column: `month` → `month_num`, `weekday` → `weekday_num`, `time_of_day` → `time_of_day_order`, `delay_category` → `delay_category_order`.

### 3. Measures
*Home → Enter data* → create an empty table named `_Measures`, then add the measures from `DAX_Measures.md`. Start with these 8:
`Total Flights`, `Operated Flights`, `Delayed Flights`, `On-Time Flights`, `OTP %`, `Cancellation Rate %`, `Avg Delay When Delayed (min)`, `Delay Minutes by Cause`.

### 4. Pages and visuals (canvas 1280 × 720)

**Page 1 – Overview**
* 5 cards: Total Flights · OTP % · Avg Delay When Delayed · Cancellation Rate % · Est. Passenger Hours Lost
* Line chart: OTP % by `dim_date[month]` (shows the fog dips in Dec and Jan)
* Bar chart: OTP % by airline, sorted descending. Under *Conditional formatting → Bars → Field value*, choose `OTP Status Colour`
* Donut chart: Delay Minutes by Cause by `fact_delay_causes[cause]`
* Column chart: Cancellation Rate % by month
* Slicers: airline and season

**Page 2 – Airports & Routes**
* Column chart: Delay Rate % by `airport_code`, sorted descending
* Table "Airport scorecard": city, region, Total Flights, OTP % (departures), Arrivals OTP %, Avg Arrival Delay
* Table "Route performance": route, Total Flights, Delay Rate %, Avg Delay When Delayed, Cancellation Rate %
* Optional: map visual with `dim_airport[latitude]`/`[longitude]`, bubble size = Total Flights (turn on map visuals in *Options → Security*)

**Page 3 – Time Patterns**
* Matrix: rows = weekday, columns = time_of_day, values = Delay Rate %. Add a background colour scale (white → dark blue)
* Column chart: Delay Rate % by `sched_dep_hour`
* Bar chart: Total Flights by delay_category
* Clustered column chart: Weather Delay Minutes vs Late Aircraft Delay Minutes by season

### 5. Finishing touches
* Theme: *View → Themes* → pick a navy/blue theme, or use primary colour `#1F4E79` with accent `#E07A1F`
* Add tooltips: Avg Arrival Delay and Total Delay Minutes on the charts
* Set up drill-through from an airport to a route-detail page (optional, good for interviews)
* Publish to Power BI Service and add the link to your resume or LinkedIn

---

## Interview talking points
* **Why a star schema?** It gives fast filtering, simpler DAX, and one place for each attribute.
* **Why an inactive relationship?** One airport dimension plays two roles (origin and destination). `USERELATIONSHIP` switches between them inside a single measure.
* **Why `DIVIDE`?** It avoids divide-by-zero errors on filtered-out slices.
* **Why `REMOVEFILTERS` in Network OTP?** It compares any airline or airport against the whole network for the same period.
