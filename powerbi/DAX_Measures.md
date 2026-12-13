# DAX Measures - Flight Delay Dashboard

All measures live in the `_Measures` table, grouped by display folder.

## 1 Volume

### Total Flights
_All scheduled flights_

```dax
Total Flights =
COUNTROWS ( fact_flights )
```
Format: `#,0`

### Operated Flights
_Flown and not diverted_

```dax
Operated Flights =
CALCULATE ( COUNTROWS ( fact_flights ), fact_flights[operated] = 1 )
```
Format: `#,0`

### Delayed Flights
_Arrived 15+ min late_

```dax
Delayed Flights =
CALCULATE ( COUNTROWS ( fact_flights ), fact_flights[is_delayed] = 1 )
```
Format: `#,0`

### On-Time Flights
```dax
On-Time Flights =
[Operated Flights] - [Delayed Flights]
```
Format: `#,0`

### Cancelled Flights
```dax
Cancelled Flights =
CALCULATE ( COUNTROWS ( fact_flights ), fact_flights[cancelled] = 1 )
```
Format: `#,0`

### Diverted Flights
```dax
Diverted Flights =
CALCULATE ( COUNTROWS ( fact_flights ), fact_flights[diverted] = 1 )
```
Format: `#,0`

## 2 Performance

### OTP %
_On-time performance: arrived < 15 min late_

```dax
OTP % =
DIVIDE ( [On-Time Flights], [Operated Flights] )
```
Format: `0.0%`

### Delay Rate %
```dax
Delay Rate % =
DIVIDE ( [Delayed Flights], [Operated Flights] )
```
Format: `0.0%`

### Cancellation Rate %
```dax
Cancellation Rate % =
DIVIDE ( [Cancelled Flights], [Total Flights] )
```
Format: `0.00%`

### Avg Arrival Delay (min)
_All operated flights, early arrivals count as negative_

```dax
Avg Arrival Delay (min) =
CALCULATE ( AVERAGE ( fact_flights[arr_delay_min] ), fact_flights[operated] = 1 )
```
Format: `0.0`

### Avg Delay When Delayed (min)
```dax
Avg Delay When Delayed (min) =
CALCULATE ( AVERAGE ( fact_flights[arr_delay_min] ), fact_flights[is_delayed] = 1 )
```
Format: `0`

### Total Delay Minutes
```dax
Total Delay Minutes =
CALCULATE ( SUM ( fact_flights[arr_delay_min] ), fact_flights[is_delayed] = 1 )
```
Format: `#,0`

### Arrivals OTP %
_OTP measured at the destination airport (uses the inactive relationship)_

```dax
Arrivals OTP % =
CALCULATE ( [OTP %], USERELATIONSHIP ( fact_flights[destination], dim_airport[airport_code] ) )
```
Format: `0.0%`

## 3 Causes

### Delay Minutes by Cause
```dax
Delay Minutes by Cause =
SUM ( fact_delay_causes[delay_minutes] )
```
Format: `#,0`

### Cause Share %
```dax
Cause Share % =
DIVIDE ( [Delay Minutes by Cause], CALCULATE ( [Delay Minutes by Cause], REMOVEFILTERS ( fact_delay_causes[cause] ) ) )
```
Format: `0.0%`

### Weather Delay Minutes
```dax
Weather Delay Minutes =
CALCULATE ( [Delay Minutes by Cause], fact_delay_causes[cause] = "Weather" )
```
Format: `#,0`

### Late Aircraft Delay Minutes
```dax
Late Aircraft Delay Minutes =
CALCULATE ( [Delay Minutes by Cause], fact_delay_causes[cause] = "Late-arriving Aircraft" )
```
Format: `#,0`

## 4 Comparison

### Network OTP %
_Benchmark ignoring airline/airport filters_

```dax
Network OTP % =
CALCULATE ( [OTP %], REMOVEFILTERS ( dim_airline ), REMOVEFILTERS ( dim_airport ) )
```
Format: `0.0%`

### OTP vs Network (pp)
_Percentage points above/below network_

```dax
OTP vs Network (pp) =
( [OTP %] - [Network OTP %] ) * 100
```
Format: `+0.0;-0.0;0.0`

### OTP % Prev Month
```dax
OTP % Prev Month =
CALCULATE ( [OTP %], DATEADD ( dim_date[date], -1, MONTH ) )
```
Format: `0.0%`

### OTP % MoM Change (pp)
```dax
OTP % MoM Change (pp) =
VAR cur = [OTP %] VAR prev = [OTP % Prev Month] RETURN IF ( NOT ISBLANK ( prev ), ( cur - prev ) * 100 )
```
Format: `+0.0;-0.0;0.0`

### Airline OTP Rank
```dax
Airline OTP Rank =
IF ( HASONEVALUE ( dim_airline[airline] ), RANKX ( ALL ( dim_airline[airline] ), [OTP %], , DESC ) )
```
Format: `0`

## 5 Impact

### Est. Passenger Hours Lost
_Assumes 150 passengers per flight on average_

```dax
Est. Passenger Hours Lost =
[Total Delay Minutes] * 150 / 60
```
Format: `#,0`

### OTP Status Colour
_Use in conditional formatting > Field value_

```dax
OTP Status Colour =
SWITCH ( TRUE (), [OTP %] >= 0.80, "#2E7D32", [OTP %] >= 0.75, "#E07A1F", "#C62828" )
```
Format: `text`
