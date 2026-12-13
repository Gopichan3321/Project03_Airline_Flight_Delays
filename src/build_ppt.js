// build_ppt.js - project presentation for the flight-delay analysis
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

const S = JSON.parse(fs.readFileSync("/tmp/stats.json"));
const OUT = path.join(__dirname, "..", "presentation", "Flight_Delay_Analysis_Presentation.pptx");
fs.mkdirSync(path.dirname(OUT), { recursive: true });

const THEME = {
  name: "Runway Dusk", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "13233D", lt1: "FFFFFF", dk2: "0B1F3A", lt2: "EEF3F8",
    accent1: "0B1F3A", accent2: "F28C28", accent3: "4FA3D9", accent4: "8A97A8", accent5: "C9D6E3", accent6: "2E7D32",
    hlink: "1C6FB5", folHlink: "6B4E9B" },
};
const HEX = THEME.colors;
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Airline Flight Delay Analysis"; pres.author = "Data Analytics Portfolio";
const C = pres.SchemeColor;

// ---------- layouts ----------
pres.defineSlideMaster({
  title: "Title Dark", background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.3, w: 11.5, h: 1.4, fontSize: 48, bold: true, color: C.background1, fontFace: "Cambria", valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.85, w: 11.5, h: 1.0, fontSize: 20, color: C.accent5, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "Content", background: { color: C.background1 },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.9, fontSize: 32, bold: true, color: C.text2, fontFace: "Cambria", valign: "middle", align: "left", margin: 0 }, text: "" } },
    { text: { text: "Project 3 · Airline Flight Delay Analysis · Python + Power BI", options: { x: 0.6, y: 7.0, w: 8, h: 0.3, fontSize: 10, color: C.accent4, margin: 0 } } },
  ],
  slideNumber: { x: 12.3, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent4, align: "right" },
});
pres.defineSlideMaster({
  title: "Closing Dark", background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.9, fontSize: 32, bold: true, color: C.background1, fontFace: "Cambria", valign: "middle", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.3, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent5, align: "right" },
});

const pct = (v, d = 1) => (v * 100).toFixed(d) + "%";
const chartBase = () => ({
  catAxisLabelColor: "13233D", valAxisLabelColor: "8A97A8", catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
  catAxisLabelFontSize: 12, valAxisLabelFontSize: 11, dataLabelFontFace: "+mn-lt", dataLabelFontSize: 11, dataLabelColor: "13233D",
  valGridLine: { color: "E3E8EE", size: 0.75 }, catGridLine: { style: "none" }, showLegend: false,
  titleFontFace: "+mn-lt", titleFontSize: 13, titleColor: "13233D",
});
function takeaway(slide, x, y, w, h, head, lines, name) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: C.background2 }, line: { type: "none" }, rectRadius: 0.12, objectName: name + " card" });
  slide.addText([{ text: head, options: { bold: true, fontSize: 18, color: C.text2, breakLine: true } },
    ...lines.map((t, i) => ({ text: t, options: { bullet: true, fontSize: 15, color: C.text1, paraSpaceBefore: 8, breakLine: i < lines.length - 1 } }))],
  { x: x + 0.25, y: y + 0.2, w: w - 0.5, h: h - 0.4, valign: "top", isTextBox: true, objectName: name + " text" });
}
function badge(slide, x, y, n, fill, name) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: 0.55, h: 0.55, fill: { color: fill }, line: { type: "none" }, objectName: name });
  slide.addText(String(n), { x, y, w: 0.55, h: 0.55, align: "center", valign: "middle", bold: true, fontSize: 16, color: C.background1, margin: 0, isTextBox: true, objectName: name + " num" });
}

// ---------- 1. title ----------
pres.addSection({ title: "Introduction" });
let s = pres.addSlide({ masterName: "Title Dark", sectionTitle: "Introduction" });
s.addText("Airline Flight Delay Analysis", { placeholder: "title" });
s.addText("Python + Power BI  ·  110,000 Indian domestic flights, 2024  ·  Data Analytics Portfolio, Project 3", { placeholder: "body" });
s.addShape(pres.shapes.OVAL, { x: 10.6, y: 0.6, w: 1.8, h: 1.8, fill: { color: C.accent2 }, line: { type: "none" }, objectName: "sun" });
s.addText(pct(S.otp), { x: 10.6, y: 0.85, w: 1.8, h: 0.8, align: "center", fontSize: 30, bold: true, color: C.background1, margin: 0, isTextBox: true, objectName: "otp hero" });
s.addText("on-time", { x: 10.6, y: 1.55, w: 1.8, h: 0.4, align: "center", fontSize: 14, color: C.background1, margin: 0, isTextBox: true, objectName: "otp hero label" });
s.addNotes("Introduce the project: an end-to-end analysis of why flights are delayed, using Python for data work and Power BI for the dashboard. Headline: only about 78% of flights arrived on time.");

// ---------- 2. problem & approach ----------
s = pres.addSlide({ masterName: "Content", sectionTitle: "Introduction" });
s.addText("One in five flights arrives late. Where, when and why?", { placeholder: "title" });
s.addText("Business questions", { x: 0.6, y: 1.5, w: 5.4, h: 0.4, fontSize: 18, bold: true, color: C.text2, margin: 0, isTextBox: true });
s.addText([
  "Which airlines and airports perform worst?",
  "Which months, days and hours carry the most delay?",
  "What share of delay comes from each root cause?",
  "Which actions would lift on-time performance the most?",
].map((t, i, a) => ({ text: t, options: { bullet: true, breakLine: i < a.length - 1, paraSpaceAfter: 10 } })),
{ x: 0.6, y: 2.0, w: 5.4, h: 2.6, fontSize: 16, color: C.text1, valign: "top", margin: 0, isTextBox: true, objectName: "questions" });
const steps = [["Generate", "Synthetic dataset, 110K rows"], ["Clean", "Duplicates, text, sentinels"], ["Engineer", "Time, season, route, cause"],
  ["Analyse", "EDA + statistical tests"], ["Visualise", "Power BI star schema + DAX"]];
steps.forEach(([h, d], i) => {
  const y = 1.5 + i * 1.05;
  badge(s, 6.9, y + 0.12, i + 1, i === 4 ? C.accent2 : C.text2, "step " + (i + 1));
  s.addText([{ text: h, options: { bold: true, fontSize: 17, color: C.text2, breakLine: true } }, { text: d, options: { fontSize: 14, color: C.accent4 } }],
    { x: 7.65, y, w: 5, h: 0.8, valign: "middle", margin: 0, isTextBox: true, objectName: "step text " + (i + 1) });
});
s.addNotes("Frame the four business questions, then walk through the five-step pipeline from raw data to the Power BI dashboard.");

// ---------- 3. data & cleaning ----------
pres.addSection({ title: "Data" });
s = pres.addSlide({ masterName: "Content", sectionTitle: "Data" });
s.addText("Raw data needed real cleaning before any analysis", { placeholder: "title" });
const clean = [["660", "duplicate rows removed"], ["25 → 6", "airline spellings standardised"], ["2,273", "lower-case airport codes fixed"],
  ["847", "missing delays rebuilt from timestamps"], ["179", "'9999' legacy placeholders removed"], ["0", "nulls left in operated-flight delays"]];
clean.forEach(([n, l], i) => {
  const col = i % 3, row = Math.floor(i / 3), x = 0.6 + col * 4.1, y = 1.55 + row * 2.0;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 3.8, h: 1.7, fill: { color: i === 5 ? C.text2 : C.background2 }, line: { type: "none" }, rectRadius: 0.12, objectName: "clean card " + i });
  s.addText(n, { x: x + 0.25, y: y + 0.15, w: 3.3, h: 0.85, fontSize: 40, bold: true, color: i === 5 ? C.accent2 : C.text2, fontFace: "Cambria", margin: 0, isTextBox: true, objectName: "clean num " + i });
  s.addText(l, { x: x + 0.25, y: y + 1.0, w: 3.3, h: 0.5, fontSize: 15, color: i === 5 ? C.background1 : C.text1, margin: 0, isTextBox: true, objectName: "clean label " + i });
});
s.addText("Dataset: 110,660 raw rows → 110,000 clean flights · 18 airports · 6 fictional airlines · Jan–Dec 2024. Synthetic data modelled on the Kaggle / US BTS on-time dataset.",
  { x: 0.6, y: 5.7, w: 12.1, h: 0.8, fontSize: 14, color: C.accent4, margin: 0, isTextBox: true, objectName: "dataset note" });
s.addNotes("Explain why the data was synthetic (Kaggle was not reachable) and what it mirrors. Then explain each cleaning fix. Interviewers like hearing that missing delays were rebuilt from timestamps rather than dropped.");

// ---------- 4. KPIs ----------
pres.addSection({ title: "Findings" });
s = pres.addSlide({ masterName: "Content", sectionTitle: "Findings" });
s.addText("2.3 million passenger-hours lost to delays in one year", { placeholder: "title" });
const kpis = [[pct(S.otp), "On-time performance", C.text2], [S.delayed.toLocaleString("en-IN"), "Flights delayed 15+ min", C.text2],
  [Math.round(S.avg_delayed) + " min", "Average delay when late", C.text2], [pct(S.cxl, 2), "Cancellation rate", C.accent2]];
kpis.forEach(([n, l, col], i) => {
  const x = 0.6 + i * 3.08;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.6, w: 2.85, h: 2.2, fill: { color: C.background2 }, line: { type: "none" }, rectRadius: 0.12, objectName: "kpi card " + i });
  s.addText(n, { x: x + 0.2, y: 1.85, w: 2.45, h: 1.0, fontSize: 40, bold: true, color: col, fontFace: "Cambria", align: "center", margin: 0, isTextBox: true, objectName: "kpi num " + i });
  s.addText(l, { x: x + 0.2, y: 2.9, w: 2.45, h: 0.6, fontSize: 15, color: C.text1, align: "center", margin: 0, isTextBox: true, objectName: "kpi label " + i });
});
s.addText([
  { text: "What this means: ", options: { bold: true, color: C.text2 } },
  { text: `${S.delay_min.toLocaleString("en-IN")} delay minutes × ~150 passengers per flight ≈ ${(S.pax_hours / 1e6).toFixed(1)} million passenger-hours. Even a 3-point OTP gain would save roughly 300,000 passenger-hours a year.` },
], { x: 0.6, y: 4.3, w: 12.1, h: 1.3, fontSize: 17, color: C.text1, margin: 0, valign: "top", isTextBox: true, objectName: "kpi meaning" });
s.addNotes("The 150-passengers-per-flight figure is an assumption for sizing the impact. Say so if asked.");

// ---------- 5. airlines ----------
s = pres.addSlide({ masterName: "Content", sectionTitle: "Findings" });
s.addText("DeccanWings trails the leader by 6 points of OTP", { placeholder: "title" });
const air = Object.entries(S.otp_air);
s.addChart(pres.charts.BAR, [{ name: "OTP %", labels: air.map(a => a[0]), values: air.map(a => +(a[1] * 100).toFixed(1)) }], {
  ...chartBase(), x: 0.6, y: 1.5, w: 7.6, h: 5.2, barDir: "bar", catAxisOrientation: "maxMin",
  chartColors: air.map(a => a[0] === "DeccanWings" ? "F28C28" : "0B1F3A"), showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: '0.0"%"',
  valAxisMinVal: 60, valAxisMaxVal: 85, valAxisLabelFormatCode: '0"%"', showTitle: true, title: "On-time performance by airline, 2024", objectName: "airline chart",
});
takeaway(s, 8.6, 1.5, 4.1, 5.2, "Why it matters", [
  "The gap is statistically significant (chi-square p < 0.001)",
  "Low-cost carriers with tight turnarounds show more carrier and knock-on delay",
  "DeccanWings also has the highest cancellation propensity",
], "airline");
s.addNotes("Read the chart top to bottom. Point out the chi-square test so the audience knows this isn't random variation.");

// ---------- 6. months ----------
s = pres.addSlide({ masterName: "Content", sectionTitle: "Findings" });
s.addText("Fog in Dec–Jan and the monsoon drag OTP down", { placeholder: "title" });
const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
s.addChart(pres.charts.LINE, [{ name: "OTP %", labels: months, values: S.otp_month.map(v => +(v * 100).toFixed(1)) }], {
  ...chartBase(), x: 0.6, y: 1.5, w: 7.6, h: 5.2, chartColors: ["0B1F3A"], lineSize: 3, lineDataSymbol: "circle", lineDataSymbolSize: 9,
  showValue: true, dataLabelPosition: "t", dataLabelFormatCode: '0"%"', valAxisMinVal: 65, valAxisMaxVal: 86, valAxisLabelFormatCode: '0"%"',
  showTitle: true, title: "Monthly on-time performance, 2024", objectName: "month chart",
});
takeaway(s, 8.6, 1.5, 4.1, 5.2, "Two weak seasons", [
  `Jan ${pct(S.otp_month[0], 0)} and Dec ${pct(S.otp_month[11], 0)}: north-India fog`,
  "Jun–Sep sits at 76–77%: monsoon on the west coast",
  `December cancellations reach ${pct(S.cxl_month[11])}, the highest of the year`,
], "month");
s.addNotes("The good months sit around 82%. Fog and monsoon take 5 to 12 points off that.");

// ---------- 7. causes ----------
s = pres.addSlide({ masterName: "Content", sectionTitle: "Findings" });
s.addText("Knock-on delays are the single biggest cause", { placeholder: "title" });
const cz = Object.entries(S.cause);
s.addChart(pres.charts.DOUGHNUT, [{ name: "Share", labels: cz.map(c => c[0]), values: cz.map(c => +(c[1] * 100).toFixed(1)) }], {
  x: 0.6, y: 1.4, w: 6.4, h: 5.4, holeSize: 55, chartColors: ["F28C28", "4FA3D9", "0B1F3A", "8A97A8", "C9D6E3"],
  showLegend: true, legendPos: "r", legendFontFace: "+mn-lt", legendFontSize: 13, legendColor: "13233D",
  showValue: false, showPercent: true, showLabel: false, dataLabelColor: "FFFFFF", dataLabelFontSize: 12, dataLabelFontFace: "+mn-lt", dataLabelFontBold: true,
  showTitle: true, title: "Share of total delay minutes", titleFontFace: "+mn-lt", titleFontSize: 13, titleColor: "13233D", objectName: "cause chart",
});
takeaway(s, 7.4, 1.5, 5.3, 5.2, "Reading the causes", [
  `Late-arriving aircraft causes ${pct(S.cause["Late-arriving Aircraft"], 0)}: one late flight delays the next ones that use the same aircraft`,
  "Weather and carrier issues each cause about 24%",
  "ATC and airport congestion causes 20%, concentrated at BOM and DEL",
  "Fixing the first delay of the day protects every later flight",
], "cause");
s.addNotes("This is the key insight: the biggest lever is not weather, it's knock-on delay, which airlines can control.");

// ---------- 8. hours ----------
s = pres.addSlide({ masterName: "Content", sectionTitle: "Findings" });
s.addText("Delays build up through the day", { placeholder: "title" });
const hrs = Object.entries(S.hour);
s.addChart(pres.charts.BAR, [{ name: "Delay rate", labels: hrs.map(h => h[0].padStart(2, "0")), values: hrs.map(h => +(h[1] * 100).toFixed(1)) }], {
  ...chartBase(), x: 0.6, y: 1.5, w: 8.4, h: 5.2, barDir: "col", barGapWidthPct: 40,
  chartColors: hrs.map(h => +h[0] >= 18 ? "F28C28" : "0B1F3A"), valAxisMinVal: 0, valAxisMaxVal: 30, valAxisLabelFormatCode: '0"%"',
  showTitle: true, title: "% of flights delayed by scheduled departure hour", catAxisTitle: "Departure hour", showCatAxisTitle: true,
  catAxisTitleFontSize: 12, catAxisTitleColor: "8A97A8", objectName: "hour chart",
});
s.addText([{ text: pct(S.tod["Evening (18-24)"], 0), options: { fontSize: 54, bold: true, color: C.accent2, fontFace: "Cambria", breakLine: true } },
  { text: "of evening flights are delayed", options: { fontSize: 16, color: C.text1, breakLine: true } },
  { text: " ", options: { fontSize: 12, breakLine: true } },
  { text: pct(S.tod["Midday (09-13)"], 0), options: { fontSize: 54, bold: true, color: C.text2, fontFace: "Cambria", breakLine: true } },
  { text: "at midday, the best slot", options: { fontSize: 16, color: C.text1 } }],
{ x: 9.4, y: 1.7, w: 3.3, h: 4.8, valign: "top", margin: 0, isTextBox: true, objectName: "hour callouts" });
s.addNotes("Evening flights inherit the delays from earlier rotations of the same aircraft. Friday and Sunday evenings are the worst cells in the heatmap.");

// ---------- 9. airports ----------
s = pres.addSlide({ masterName: "Content", sectionTitle: "Findings" });
s.addText("Mumbai and Delhi hubs have the most departure delays", { placeholder: "title" });
const aps = Object.entries(S.airport).slice(0, 10);
s.addChart(pres.charts.BAR, [{ name: "Delay rate", labels: aps.map(a => a[0]), values: aps.map(a => +(a[1] * 100).toFixed(1)) }], {
  ...chartBase(), x: 0.6, y: 1.5, w: 7.6, h: 5.2, barDir: "col", chartColors: aps.map((a, i) => i < 2 ? "F28C28" : "0B1F3A"),
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: '0.0"%"', valAxisMinVal: 0, valAxisMaxVal: 30, valAxisLabelFormatCode: '0"%"',
  showTitle: true, title: "Departure delay rate, 10 worst origin airports", objectName: "airport chart",
});
takeaway(s, 8.6, 1.5, 4.1, 5.2, "Hub congestion", [
  "BOM (24.9%) and DEL (23.9%) lead: congestion adds ATC and airport delays",
  "GOI, TRV, PNQ and COK rank high because of the monsoon",
  "AMD, HYD and MAA perform best (19% or less)",
], "airport");
s.addNotes("Combine with the Power BI Airports page: the arrivals OTP measure uses the inactive destination relationship.");

// ---------- 10. fog ----------
s = pres.addSlide({ masterName: "Content", sectionTitle: "Findings" });
s.addText("Northern winter fog: 7× more morning cancellations", { placeholder: "title" });
s.addChart(pres.charts.BAR, [
  { name: "Before 10 AM", labels: ["Dec–Jan", "Rest of year"], values: [6.4, 0.9] },
  { name: "After 10 AM", labels: ["Dec–Jan", "Rest of year"], values: [0.7, 0.8] },
], { ...chartBase(), x: 0.6, y: 1.5, w: 7.6, h: 5.2, barDir: "col", chartColors: ["F28C28", "8A97A8"], showLegend: true, legendPos: "t",
  legendFontFace: "+mn-lt", legendFontSize: 12, legendColor: "13233D",
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: '0.0"%"', valAxisMinVal: 0, valAxisMaxVal: 8, valAxisLabelFormatCode: '0"%"',
  showTitle: true, title: "Cancellation rate, north-India airports", objectName: "fog chart" });
takeaway(s, 8.6, 1.5, 4.1, 5.2, "A predictable risk", [
  "Affects DEL, LKO, JAI, PAT, VNS, IXC, SXR, CCU and GAU",
  "Cancellations after 10 AM barely change",
  "Moving early departures or using CAT-III trained crews in Dec–Jan targets the problem directly",
], "fog");
s.addNotes("Because fog is seasonal and predictable, airlines can plan around it by retiming schedules and assigning fog-qualified crews and aircraft.");

// ---------- 11. Power BI ----------
pres.addSection({ title: "Dashboard" });
s = pres.addSlide({ masterName: "Content", sectionTitle: "Dashboard" });
s.addText("Power BI: a star schema with 24 DAX measures", { placeholder: "title" });
const box = (x, y, w, t, sub, dark, n) => {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.95, fill: { color: dark ? C.text2 : C.background2 }, line: { color: dark ? C.text2 : C.accent5, width: 1 }, rectRadius: 0.1, objectName: n });
  s.addText([{ text: t, options: { bold: true, fontSize: 15, color: dark ? C.background1 : C.text2, breakLine: true } }, { text: sub, options: { fontSize: 12, color: dark ? C.accent5 : C.accent4 } }],
    { x: x + 0.1, y, w: w - 0.2, h: 0.95, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: n + " text" });
};
box(2.6, 3.0, 2.6, "fact_flights", "110,000 rows", true, "fact");
box(0.6, 1.5, 2.3, "dim_date", "Season, month", false, "dim date");
box(4.9, 1.5, 2.3, "dim_airline", "6 airlines", false, "dim airline");
box(0.6, 4.6, 2.3, "dim_airport", "Origin + destination", false, "dim airport");
box(4.9, 4.6, 2.3, "fact_delay_causes", "27,840 rows", false, "causes");
[[1.75, 2.45, 2.9, 3.0], [6.05, 2.45, 4.6, 3.0], [1.75, 4.6, 2.9, 3.95], [6.05, 4.6, 4.6, 3.95]].forEach(([x1, y1, x2, y2], i) =>
  s.addShape(pres.shapes.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1), flipH: (x2 < x1) !== (y2 < y1),
    line: { color: "8A97A8", width: 1.5, dashType: i === 2 ? "dash" : "solid" }, objectName: "rel " + i }));
s.addText("Dashed line = inactive destination relationship, used through USERELATIONSHIP", { x: 0.6, y: 5.75, w: 6.6, h: 0.4, fontSize: 12, italic: true, color: C.accent4, margin: 0, isTextBox: true });
takeaway(s, 7.7, 1.5, 5.0, 5.2, "3 report pages", [
  "Overview: KPI cards, monthly OTP, airline ranking, cause donut",
  "Airports & Routes: airport scorecard with departure and arrival OTP, route table",
  "Time Patterns: weekday × time heatmap, hourly delay rate",
  "Key DAX: OTP %, OTP vs Network, MoM change, Airline Rank",
], "pbi");
s.addNotes("Walk through the model. Explain the role-playing airport dimension and why the destination relationship is inactive.");

// ---------- 12. recommendations ----------
pres.addSection({ title: "Recommendations" });
s = pres.addSlide({ masterName: "Closing Dark", sectionTitle: "Recommendations" });
s.addText("Four actions to lift on-time performance", { placeholder: "title" });
const recs = [
  ["Protect the first wave", "Add 10–15 min turnaround buffer on evening rotations of low-cost carriers to cut knock-on delay (32% of minutes)."],
  ["Fog playbook for Dec–Jan", "Shift north-India departures before 10 AM later, roster CAT-III crews, and pre-cancel early to rebook passengers."],
  ["Hub slot management", "Work with BOM/DEL on slot spreading in the 18:00–22:00 peak, where ATC delay concentrates."],
  ["Airline scorecards", "Monthly OTP vs network review in Power BI. Target DeccanWings and IndiJet with carrier-delay root-cause audits."],
];
recs.forEach(([h, d], i) => {
  const x = 0.6 + (i % 2) * 6.15, y = 1.55 + Math.floor(i / 2) * 2.65;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 5.95, h: 2.4, fill: { color: "16305A" }, line: { type: "none" }, rectRadius: 0.12, objectName: "rec card " + i });
  badge(s, x + 0.3, y + 0.3, i + 1, C.accent2, "rec badge " + i);
  s.addText(h, { x: x + 1.05, y: y + 0.28, w: 4.6, h: 0.6, fontSize: 19, bold: true, color: C.background1, valign: "middle", margin: 0, isTextBox: true, objectName: "rec head " + i });
  s.addText(d, { x: x + 0.3, y: y + 1.0, w: 5.35, h: 1.25, fontSize: 15, color: C.accent5, valign: "top", margin: 0, isTextBox: true, objectName: "rec body " + i });
});
s.addNotes("Close with the actions. If asked about impact: a 3-point OTP gain saves about 300K passenger-hours a year.");

// ---------- 13. skills ----------
s = pres.addSlide({ masterName: "Content", sectionTitle: "Recommendations" });
s.addText("Skills shown in this project", { placeholder: "title" });
const skills = [["Python", "pandas cleaning, feature engineering, matplotlib/seaborn EDA"], ["Statistics", "Chi-square, Kruskal-Wallis, confidence interval"],
  ["Data modelling", "Star schema, role-playing dimension, sort-by columns"], ["DAX", "CALCULATE, USERELATIONSHIP, DATEADD, RANKX, REMOVEFILTERS"],
  ["Storytelling", "Insight → evidence → recommendation"], ["Delivery", "Reproducible scripts, PBIP project, README report"]];
skills.forEach(([h, d], i) => {
  const col = i % 3, row = Math.floor(i / 3), x = 0.6 + col * 4.1, y = 1.8 + row * 2.2;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 3.8, h: 1.8, fill: { color: C.background2 }, line: { type: "none" }, rectRadius: 0.12, objectName: "skill card " + i });
  badge(s, x + 0.25, y + 0.25, i + 1, C.text2, "skill badge " + i);
  s.addText(h, { x: x + 0.95, y: y + 0.25, w: 2.7, h: 0.55, fontSize: 18, bold: true, color: C.text2, valign: "middle", margin: 0, isTextBox: true });
  s.addText(d, { x: x + 0.25, y: y + 0.95, w: 3.3, h: 1.0, fontSize: 14, color: C.text1, valign: "top", margin: 0, isTextBox: true });
});
s.addNotes("Use this slide in interviews to connect the project to the job description.");

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
