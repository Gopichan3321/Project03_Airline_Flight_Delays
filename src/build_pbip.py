"""
build_pbip.py - writes the Power BI Project (PBIP) for the flight-delay dashboard:
  powerbi/FlightDelays.pbip
  powerbi/FlightDelays.SemanticModel/  (model.bim: tables, Power Query, relationships, DAX)
  powerbi/FlightDelays.Report/         (report.json: 3 dashboard pages)
plus powerbi/DAX_Measures.md.
"""
import json, uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "powerbi"
NAME = "FlightDelays"
SM, RP = ROOT / f"{NAME}.SemanticModel", ROOT / f"{NAME}.Report"
for d in (SM, RP):
    d.mkdir(parents=True, exist_ok=True)

M_TYPES = {"string": "type text", "int64": "Int64.Type", "double": "type number", "dateTime": "type date"}

def table(name, file, cols, hidden=(), sort_by=None, extra=None):
    """cols: list of (column, dataType). Builds a CSV-sourced import table."""
    sort_by = sort_by or {}
    types = ", ".join(f'{{"{c}", {M_TYPES[t]}}}' for c, t in cols)
    m = [
        "let",
        f'    Source = Csv.Document(File.Contents(DataFolder & "{file}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        "    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),",
        f'    Typed = Table.TransformColumnTypes(Promoted, {{{types}}}, "en-US")',
        "in",
        "    Typed",
    ]
    columns = []
    for c, t in cols:
        col = {"name": c, "dataType": t, "sourceColumn": c,
               "summarizeBy": "none" if t in ("string", "dateTime") or c.endswith(("_id", "_order", "_num", "hour")) or c in ("year",) else "sum"}
        if t == "dateTime":
            col["formatString"] = "dd-mmm-yyyy"
        if c in hidden:
            col["isHidden"] = True
        if c in sort_by:
            col["sortByColumn"] = sort_by[c]
        columns.append(col)
    t = {"name": name, "columns": columns,
         "partitions": [{"name": name, "mode": "import", "source": {"type": "m", "expression": m}}]}
    if extra:
        t.update(extra)
    return t

fact_cols = [("flight_id", "int64"), ("flight_date", "dateTime"), ("airline", "string"), ("flight_number", "string"),
             ("origin", "string"), ("destination", "string"), ("route", "string"), ("sched_dep_hour", "int64"),
             ("time_of_day", "string"), ("dep_delay_min", "double"), ("arr_delay_min", "double"), ("distance_km", "int64"),
             ("distance_band", "string"), ("cancelled", "int64"), ("cancellation_reason", "string"), ("diverted", "int64"),
             ("operated", "int64"), ("is_delayed", "int64"), ("delay_category", "string"), ("primary_cause", "string"),
             ("time_of_day_order", "int64"), ("distance_band_order", "int64"), ("delay_category_order", "int64")]
fact = table("fact_flights", "fact_flights.csv", fact_cols,
             hidden={"flight_id", "time_of_day_order", "distance_band_order", "delay_category_order", "flight_date", "airline", "origin", "destination"},
             sort_by={"time_of_day": "time_of_day_order", "distance_band": "distance_band_order", "delay_category": "delay_category_order"})

causes = table("fact_delay_causes", "fact_delay_causes.csv",
               [("flight_id", "int64"), ("cause", "string"), ("delay_minutes", "double")], hidden={"flight_id"})

date = table("dim_date", "dim_date.csv",
             [("date", "dateTime"), ("year", "int64"), ("month_num", "int64"), ("month", "string"), ("quarter", "string"),
              ("weekday", "string"), ("weekday_num", "int64"), ("is_weekend", "int64"), ("season", "string")],
             hidden={"month_num", "weekday_num"}, sort_by={"month": "month_num", "weekday": "weekday_num"},
             extra={"dataCategory": "Time"})
for c in date["columns"]:
    if c["name"] == "date":
        c["isKey"] = True

airport = table("dim_airport", "dim_airport.csv",
                [("airport_code", "string"), ("city", "string"), ("state", "string"), ("region", "string"),
                 ("latitude", "double"), ("longitude", "double")])
for c in airport["columns"]:
    if c["name"] in ("latitude", "longitude"):
        c["dataCategory"] = c["name"].capitalize(); c["summarizeBy"] = "none"
    if c["name"] == "city":
        c["dataCategory"] = "City"

airline = table("dim_airline", "dim_airline.csv",
                [("airline", "string"), ("carrier_code", "string"), ("business_model", "string")])

# ---------------- DAX measures ----------------
MEASURES = [
    # (name, expression, format, folder, description)
    ("Total Flights", "COUNTROWS ( fact_flights )", "#,0", "1 Volume", "All scheduled flights"),
    ("Operated Flights", "CALCULATE ( COUNTROWS ( fact_flights ), fact_flights[operated] = 1 )", "#,0", "1 Volume", "Flown and not diverted"),
    ("Delayed Flights", "CALCULATE ( COUNTROWS ( fact_flights ), fact_flights[is_delayed] = 1 )", "#,0", "1 Volume", "Arrived 15+ min late"),
    ("On-Time Flights", "[Operated Flights] - [Delayed Flights]", "#,0", "1 Volume", ""),
    ("Cancelled Flights", "CALCULATE ( COUNTROWS ( fact_flights ), fact_flights[cancelled] = 1 )", "#,0", "1 Volume", ""),
    ("Diverted Flights", "CALCULATE ( COUNTROWS ( fact_flights ), fact_flights[diverted] = 1 )", "#,0", "1 Volume", ""),
    ("OTP %", "DIVIDE ( [On-Time Flights], [Operated Flights] )", "0.0%", "2 Performance", "On-time performance: arrived < 15 min late"),
    ("Delay Rate %", "DIVIDE ( [Delayed Flights], [Operated Flights] )", "0.0%", "2 Performance", ""),
    ("Cancellation Rate %", "DIVIDE ( [Cancelled Flights], [Total Flights] )", "0.00%", "2 Performance", ""),
    ("Avg Arrival Delay (min)", "CALCULATE ( AVERAGE ( fact_flights[arr_delay_min] ), fact_flights[operated] = 1 )", "0.0", "2 Performance", "All operated flights, early arrivals count as negative"),
    ("Avg Delay When Delayed (min)", "CALCULATE ( AVERAGE ( fact_flights[arr_delay_min] ), fact_flights[is_delayed] = 1 )", "0", "2 Performance", ""),
    ("Total Delay Minutes", "CALCULATE ( SUM ( fact_flights[arr_delay_min] ), fact_flights[is_delayed] = 1 )", "#,0", "2 Performance", ""),
    ("Arrivals OTP %", "CALCULATE ( [OTP %], USERELATIONSHIP ( fact_flights[destination], dim_airport[airport_code] ) )", "0.0%", "2 Performance", "OTP measured at the destination airport (uses the inactive relationship)"),
    ("Delay Minutes by Cause", "SUM ( fact_delay_causes[delay_minutes] )", "#,0", "3 Causes", ""),
    ("Cause Share %", "DIVIDE ( [Delay Minutes by Cause], CALCULATE ( [Delay Minutes by Cause], REMOVEFILTERS ( fact_delay_causes[cause] ) ) )", "0.0%", "3 Causes", ""),
    ("Weather Delay Minutes", "CALCULATE ( [Delay Minutes by Cause], fact_delay_causes[cause] = \"Weather\" )", "#,0", "3 Causes", ""),
    ("Late Aircraft Delay Minutes", "CALCULATE ( [Delay Minutes by Cause], fact_delay_causes[cause] = \"Late-arriving Aircraft\" )", "#,0", "3 Causes", ""),
    ("Network OTP %", "CALCULATE ( [OTP %], REMOVEFILTERS ( dim_airline ), REMOVEFILTERS ( dim_airport ) )", "0.0%", "4 Comparison", "Benchmark ignoring airline/airport filters"),
    ("OTP vs Network (pp)", "( [OTP %] - [Network OTP %] ) * 100", "+0.0;-0.0;0.0", "4 Comparison", "Percentage points above/below network"),
    ("OTP % Prev Month", "CALCULATE ( [OTP %], DATEADD ( dim_date[date], -1, MONTH ) )", "0.0%", "4 Comparison", ""),
    ("OTP % MoM Change (pp)", "VAR cur = [OTP %] VAR prev = [OTP % Prev Month] RETURN IF ( NOT ISBLANK ( prev ), ( cur - prev ) * 100 )", "+0.0;-0.0;0.0", "4 Comparison", ""),
    ("Airline OTP Rank", "IF ( HASONEVALUE ( dim_airline[airline] ), RANKX ( ALL ( dim_airline[airline] ), [OTP %], , DESC ) )", "0", "4 Comparison", ""),
    ("Est. Passenger Hours Lost", "[Total Delay Minutes] * 150 / 60", "#,0", "5 Impact", "Assumes 150 passengers per flight on average"),
    ("OTP Status Colour", "SWITCH ( TRUE (), [OTP %] >= 0.80, \"#2E7D32\", [OTP %] >= 0.75, \"#E07A1F\", \"#C62828\" )", "", "5 Impact", "Use in conditional formatting > Field value"),
]

measures_table = {
    "name": "_Measures",
    "columns": [{"name": "Dummy", "dataType": "string", "sourceColumn": "Dummy", "isHidden": True, "summarizeBy": "none"}],
    "partitions": [{"name": "_Measures", "mode": "import",
                    "source": {"type": "m", "expression": ["let", "    Source = #table(type table [Dummy = text], {})", "in", "    Source"]}}],
    "measures": [dict(name=n, expression=e, **({"formatString": f} if f else {}), displayFolder=fo, **({"description": d} if d else {}))
                 for n, e, f, fo, d in MEASURES],
}

def rel(f_t, f_c, t_t, t_c, active=True):
    r = {"name": str(uuid.uuid4()), "fromTable": f_t, "fromColumn": f_c, "toTable": t_t, "toColumn": t_c}
    if not active:
        r["isActive"] = False
    return r

model = {
    "compatibilityLevel": 1567,
    "model": {
        "culture": "en-US",
        "dataAccessOptions": {"legacyRedirects": True, "returnErrorValuesAsNull": True},
        "defaultPowerBIDataSourceVersion": "powerBI_V3",
        "sourceQueryCulture": "en-US",
        "tables": [measures_table, fact, causes, date, airport, airline],
        "relationships": [
            rel("fact_flights", "flight_date", "dim_date", "date"),
            rel("fact_flights", "airline", "dim_airline", "airline"),
            rel("fact_flights", "origin", "dim_airport", "airport_code"),
            rel("fact_flights", "destination", "dim_airport", "airport_code", active=False),
            rel("fact_delay_causes", "flight_id", "fact_flights", "flight_id"),
        ],
        "expressions": [{
            "name": "DataFolder", "kind": "m",
            "expression": "\"C:\\PowerBI\\Project03_Airline_Flight_Delays\\data\\powerbi\\\" meta [IsParameterQuery=true, Type=\"Text\", IsParameterQueryRequired=true]",
        }],
        "annotations": [{"name": "PBI_QueryOrder", "value": json.dumps(["DataFolder", "_Measures", "fact_flights", "fact_delay_causes", "dim_date", "dim_airport", "dim_airline"])},
                        {"name": "__PBI_TimeIntelligenceEnabled", "value": "0"}],
    },
}
(SM / "model.bim").write_text(json.dumps(model, indent=2))
(SM / "definition.pbism").write_text(json.dumps({"version": "1.0", "settings": {}}, indent=2))

# ---------------- report (legacy report.json format) ----------------
ALIAS = {"_Measures": "m", "fact_flights": "f", "fact_delay_causes": "c", "dim_date": "d", "dim_airport": "a", "dim_airline": "l"}

def field(entity, prop, measure=False):
    return (entity, prop, measure)

def visual(vtype, x, y, w, h, roles, title=None, z=0, extra_objects=None, sort=None):
    used, selects, projections = [], [], {}
    for role, fields in roles.items():
        projections[role] = []
        for entity, prop, is_measure in fields:
            if entity not in used:
                used.append(entity)
            qref = f"{entity}.{prop}"
            key = "Measure" if is_measure else "Column"
            sel = {key: {"Expression": {"SourceRef": {"Source": ALIAS[entity]}}, "Property": prop}, "Name": qref}
            if sel not in selects:
                selects.append(sel)
            projections[role].append({"queryRef": qref, **({"active": True} if role in ("Category", "Rows") else {})})
    pq = {"Version": 2, "From": [{"Name": ALIAS[e], "Entity": e, "Type": 0} for e in used], "Select": selects}
    if sort:
        entity, prop, is_measure, direction = sort
        key = "Measure" if is_measure else "Column"
        pq["OrderBy"] = [{"Direction": direction, "Expression": {key: {"Expression": {"SourceRef": {"Source": ALIAS[entity]}}, "Property": prop}}}]
    sv = {"visualType": vtype, "projections": projections, "prototypeQuery": pq, "drillFilterOtherVisuals": True}
    vc = {}
    if title:
        vc["title"] = [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}},
                                       "text": {"expr": {"Literal": {"Value": f"'{title}'"}}}}}]
    if vc:
        sv["vcObjects"] = vc
    if extra_objects:
        sv["objects"] = extra_objects
    name = uuid.uuid4().hex[:20]
    cfg = {"name": name, "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": z, "width": w, "height": h}}], "singleVisual": sv}
    return {"x": x, "y": y, "z": z, "width": w, "height": h, "config": json.dumps(cfg), "filters": "[]"}

def textbox(text, x, y, w, h, size="20pt", bold=True):
    name = uuid.uuid4().hex[:20]
    para = [{"textRuns": [{"value": text, "textStyle": {"fontSize": size, "fontWeight": "bold" if bold else "normal", "color": "#1F4E79"}}]}]
    cfg = {"name": name, "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": 0, "width": w, "height": h}}],
           "singleVisual": {"visualType": "textbox", "drillFilterOtherVisuals": True,
                            "objects": {"general": [{"properties": {"paragraphs": para}}]}}}
    return {"x": x, "y": y, "z": 0, "width": w, "height": h, "config": json.dumps(cfg), "filters": "[]"}

M = lambda n: field("_Measures", n, True)
cards = ["Total Flights", "OTP %", "Avg Delay When Delayed (min)", "Cancellation Rate %", "Est. Passenger Hours Lost"]

def slicers(y=20):
    return [visual("slicer", 760, y, 250, 60, {"Values": [field("dim_airline", "airline")]}, "Airline"),
            visual("slicer", 1020, y, 240, 60, {"Values": [field("dim_date", "season")]}, "Season")]

page1 = [textbox("Flight Delay Overview - 2024", 20, 15, 720, 50)] + slicers() + \
    [visual("card", 20 + i * 250, 90, 240, 110, {"Values": [M(c)]}) for i, c in enumerate(cards)] + [
    visual("lineChart", 20, 215, 620, 240, {"Category": [field("dim_date", "month")], "Y": [M("OTP %")]}, "OTP % by month"),
    visual("clusteredBarChart", 650, 215, 610, 240, {"Category": [field("dim_airline", "airline")], "Y": [M("OTP %")]},
           "OTP % by airline", sort=("_Measures", "OTP %", True, 2)),
    visual("donutChart", 20, 465, 420, 240, {"Category": [field("fact_delay_causes", "cause")], "Y": [M("Delay Minutes by Cause")]}, "Delay minutes by cause"),
    visual("clusteredColumnChart", 450, 465, 810, 240, {"Category": [field("dim_date", "month")], "Y": [M("Cancellation Rate %")]}, "Cancellation rate by month"),
]

page2 = [textbox("Airports & Routes", 20, 15, 720, 50)] + slicers() + [
    visual("clusteredColumnChart", 20, 90, 1240, 260, {"Category": [field("dim_airport", "airport_code")], "Y": [M("Delay Rate %")]},
           "Departure delay rate by origin airport", sort=("_Measures", "Delay Rate %", True, 2)),
    visual("tableEx", 20, 365, 610, 340, {"Values": [field("dim_airport", "city"), field("dim_airport", "region"), M("Total Flights"),
                                                     M("OTP %"), M("Arrivals OTP %"), M("Avg Arrival Delay (min)")]}, "Airport scorecard"),
    visual("tableEx", 640, 365, 620, 340, {"Values": [field("fact_flights", "route"), M("Total Flights"), M("Delay Rate %"),
                                                      M("Avg Delay When Delayed (min)"), M("Cancellation Rate %")]},
           "Route performance", sort=("_Measures", "Total Flights", True, 2)),
]

page3 = [textbox("When Do Delays Happen?", 20, 15, 720, 50)] + slicers() + [
    visual("pivotTable", 20, 90, 620, 300, {"Rows": [field("dim_date", "weekday")], "Columns": [field("fact_flights", "time_of_day")],
                                            "Values": [M("Delay Rate %")]}, "Delay rate: weekday x time of day"),
    visual("clusteredColumnChart", 650, 90, 610, 300, {"Category": [field("fact_flights", "sched_dep_hour")], "Y": [M("Delay Rate %")]},
           "Delay rate by scheduled departure hour", sort=("fact_flights", "sched_dep_hour", False, 1)),
    visual("clusteredBarChart", 20, 400, 620, 305, {"Category": [field("fact_flights", "delay_category")], "Y": [M("Total Flights")]},
           "Flights by delay category", sort=("fact_flights", "delay_category", False, 1)),
    visual("clusteredColumnChart", 650, 400, 610, 305, {"Category": [field("dim_date", "season")], "Y": [M("Weather Delay Minutes"), M("Late Aircraft Delay Minutes")]},
           "Weather vs knock-on delay minutes by season"),
]

def section(i, name, visuals):
    return {"name": f"ReportSection{i}", "displayName": name, "displayOption": 1, "width": 1280, "height": 720,
            "config": "{}", "filters": "[]", "ordinal": i - 1, "visualContainers": visuals}

report = {
    "config": json.dumps({"version": "5.43", "activeSectionIndex": 0, "linguisticSchemaSyncVersion": 0, "objects": {}}),
    "layoutOptimization": 0,
    "sections": [section(1, "Overview", page1), section(2, "Airports & Routes", page2), section(3, "Time Patterns", page3)],
    "filters": "[]",
}
(RP / "report.json").write_text(json.dumps(report, indent=2))
(RP / "definition.pbir").write_text(json.dumps({"version": "4.0", "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}}}, indent=2))
(ROOT / f"{NAME}.pbip").write_text(json.dumps({"version": "1.0", "artifacts": [{"report": {"path": f"{NAME}.Report"}}],
                                               "settings": {"enableAutoRecovery": True}}, indent=2))
(ROOT / ".gitignore").write_text("**/.pbi/localSettings.json\n**/.pbi/cache.abf\n")

# ---------------- DAX reference ----------------
lines = ["# DAX Measures - Flight Delay Dashboard", "",
         "All measures live in the `_Measures` table, grouped by display folder.", ""]
folder = None
for n, e, f, fo, d in MEASURES:
    if fo != folder:
        lines += [f"## {fo}", ""]; folder = fo
    lines += [f"### {n}", *( [f"_{d}_", ""] if d else [] ), "```dax", f"{n} =", e, "```", f"Format: `{f or 'text'}`", ""]
(ROOT / "DAX_Measures.md").write_text("\n".join(lines))
print("PBIP written:", sorted(p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file()))
