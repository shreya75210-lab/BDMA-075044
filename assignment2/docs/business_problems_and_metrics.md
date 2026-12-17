# Assignment 2 — Business Problems and Metrics

This assignment uses the same F1DB 2015–2026 dataset as the reference assignment but applies different business questions and aggregation pipelines. The two problems below are original to this submission.

## BP1 — Qualifying-to-Race Performance

**Stakeholder:** Sporting director, race-engineering lead or driver-performance analyst.  
**Decision supported:** Identify driver/constructor pairings and constructor-seasons that tend to convert qualifying pace into strong classified race finishes, and those that commonly gain or lose places after the start.

### Analytical population

- Join each qualifying record to the same driver's race result for the same Grand Prix, using raceId + driverId.
- Both qualifying and race positionNumber must be greater than zero.
- Only classified race finishes are included in finish-position averages. Non-classified results such as DNF/DNS/DSQ are not interpreted as numeric finish positions.
- Driver/constructor pairings require at least 10 matched classified finishes in Q1.
- Constructor-season groups require at least 5 matched classified finishes in Q2.

### Metrics

| Metric | Definition |
|---|---|
| Matched classified finishes | Number of qualifying records successfully matched to a classified Grand Prix finish |
| Average qualifying position | Mean of qualifying positionNumber |
| Average finish position | Mean of race positionNumber for the matched classified finishes |
| Positions gained | Qualifying position minus finishing position; positive means places gained |
| Average positions gained | Mean of positions gained over matched classified finishes |
| Podium rate | Podium finishes (position 1–3) divided by matched classified finishes × 100 |
| Grand Prix points | Sum of race-result points; null values contribute zero to the sum |

### Pipelines

- **Q1 — Driver conversion:** groups by driver and constructor across the full period, then joins driver and constructor names. It ranks qualifying-to-race position conversion and podium rate.
- **Q2 — Constructor-season conversion:** groups by season and constructor to show how conversion varies year to year.

### Interpretation

A positive average positions-gained result means the driver typically finished ahead of their qualifying position. A negative result means the average classified finish was behind the qualifying position. Results should be read with the number of matched classified finishes and podium rate; averages alone may conceal variation.

### Limitations

This is a classified-finisher analysis. It does not measure the full outcome of every qualifying participant because non-classified race results are excluded from finish-position averages. It does not isolate car pace, starting penalties, weather, safety cars, race strategy, teammate roles or track characteristics. It does not prove qualifying performance causes race performance.

---

## BP2 — Pit-Stop Service Efficiency

**Stakeholder:** Team operations director, pit-crew performance lead or race-strategy analyst.  
**Decision supported:** Compare recorded pit-stop service profiles across circuit environments, constructor operations and individual circuits to identify where pit-stop process review may be useful.

### Analytical population

- Use pit-stop events with numeric timeMillis > 0 and a valid race reference.
- Join pit_stops.raceId to races.id to obtain circuit type and circuit identity.
- Constructor comparison joins constructorId to the constructors master collection.
- Circuit comparison joins races.circuitId to circuits.id.
- Q1 constructor/circuit-type groups require at least 30 recorded stops.
- Q2 circuits require at least 50 recorded stops.

### Metrics

| Metric | Definition |
|---|---|
| Pit-stop count | Number of valid recorded stop events |
| Races with pit stop | Number of distinct race IDs containing an included stop for that group |
| Stops per race | Pit-stop count divided by distinct races in the group |
| Drivers | Number of distinct drivers with an included stop |
| Average stop duration | Mean timeMillis divided by 1,000, reported in seconds |
| Longest stop | Maximum timeMillis divided by 1,000, reported in seconds |
| Stops over 30 seconds | Count of records where timeMillis > 30,000 |

### Pipelines

- **Q1 — Circuit type and constructor:** compares each constructor's stop count, stops per race, average/longest duration and over-30-second count by race circuit type.
- **Q2 — Circuit-level profile:** compares these operational metrics by circuit name and circuit type.

### Interpretation

Higher stops per race may reflect different race, tyre or circuit conditions and should not automatically be interpreted as inefficient strategy. Longer recorded stop times may be candidates for operational review, but the dataset does not contain enough context to attribute their cause to crew performance.

### Limitations

Stop duration is affected by safety cars, damage repairs, penalties, tyre strategy, pit-lane layout, race conditions and event-specific circumstances. The pipeline is descriptive and does not control for these factors. A recorded service duration over 30 seconds is a screening threshold, not a universal definition of a failed stop. These metrics do not prove causation or rank the intrinsic skill of crews.
