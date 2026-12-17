# Assignment 2 — MongoDB aggregation pipelines

All three analyses use the shared F1DB 2015–2026 dataset in the `F1_analytics_2015-2026` database. Each JSON file is a metadata wrapper. In MongoDB Compass, choose the collection named in the wrapper and import only its `pipeline` array.

| Query | Starting collection | Business question |
|---|---|---|
| `BP1_Q1_overall_constructor_reliability.json` | `race_results` | Which constructors have the highest and lowest DNF rates across the full period? |
| `BP1_Q2_seasonal_constructor_reliability.json` | `race_results` | How does DNF rate vary by constructor and season? |
| `BP2_Q1_leading_driver_points_concentration.json` | `race_results` | How dependent is each constructor-season's Grand Prix points total on its leading participating driver? |

## Pipeline design and stage logic

### BP1 Q1 — Overall constructor reliability

1. `$set` converts each race-result status into numeric flags for an actual start, DNF, DSQ, NC and classified finish.
2. `$group` rolls these flags up by constructor, avoiding repeated conditional expressions inside every accumulator.
3. `$match` keeps constructors with at least 100 actual starts.
4. A correlated `$lookup` retrieves the constructor name and nationality.
5. `$set` calculates DNF and classified-finish percentages; `$project` creates the final readable output.

### BP1 Q2 — Seasonal constructor reliability

1. `$match` restricts the analysis to the 2015–2026 window and records with the required grouping fields.
2. `$project` creates status flags before aggregation.
3. `$group` calculates constructor-season counts and status totals.
4. A minimum of 20 actual starts is applied before calculating the rate.
5. `$setWindowFields` with `$rank` ranks constructors within each season by DNF rate; the final display uses start volume and constructor name to order ties.
6. A correlated `$lookup` adds constructor names.

### BP2 Q1 — Leading-driver points concentration

1. `$project` replaces null Grand Prix points with zero and flags DNS/DNP rows as non-starts.
2. The first `$group` aggregates points and actual starts for each driver-constructor-season combination.
3. `$match` removes drivers with no actual start for that constructor-season.
4. The second `$group` builds team totals and uses MongoDB's `$top` accumulator twice to identify the highest- and lowest-scoring participating drivers.
5. `$match` retains teams with at least 30 starts and at least two participating drivers.
6. Two `$lookup` stages add constructor and leading-driver names. `$set` calculates leading-driver points share and the points gap.

## Definitions applied consistently

- Actual starts exclude statuses `DNS` and `DNP`.
- DNF, DSQ and NC remain separate status categories. A DNF is not assumed to be a mechanical failure.
- DNF rate = DNF count ÷ actual starts × 100.
- Classified-finish rate = records with a numeric finishing position ÷ actual starts × 100.
- Driver points are summed from Grand Prix race results only; null points count as zero. Sprint points are not included.
- A participating driver has at least one actual start for that constructor in that season.
- Leading-driver share = leading participating driver's GP points ÷ team GP points × 100. It is null when team GP points are zero.
- The BP2 team denominator includes points and starts from participating drivers only.
- Driver ID is the deterministic tie-breaker when two drivers have equal points.

The runnable versions are also in `assignment2/mongosh/assignment2.js`. The GitHub Actions workflow executes the script against MongoDB 7.0 and records the actual output in `assignment2/outputs/mongosh_results.txt`.
