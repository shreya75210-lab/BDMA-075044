# MongoDB Aggregation Pipelines

Each JSON file is a Compass-ready wrapper with metadata and a pipeline array. In MongoDB Compass Aggregations, import only the array contained in pipeline.

| Query file | Starting collection | Business question |
|---|---|---|
| BP1_Q1_driver_qualifying_to_race.json | qualifying_results | Driver/constructor qualifying-to-race conversion over the full period |
| BP1_Q2_constructor_season_conversion.json | qualifying_results | Constructor qualifying conversion by season |
| BP2_Q1_pit_stop_service_by_circuit_type.json | pit_stops | Pit-stop duration/frequency by circuit type and constructor |
| BP2_Q2_pit_stop_service_by_circuit.json | pit_stops | Pit-stop duration/frequency by circuit |

## How the pipelines work

### BP1 Q1 — Driver conversion
$match selects numeric qualifying positions. A correlated $lookup matches the same raceId + driverId in race_results and requires a numeric classified finish. $project calculates qualifying-minus-finish places gained. $group computes averages, podiums and points by driver/constructor. Two lookups append driver and constructor names.

### BP1 Q2 — Constructor-season conversion
Uses the same matched qualifying/race observations, but groups by year and race constructor. The five-finish minimum filters tiny samples before constructor names and conversion metrics are projected.

### BP2 Q1 — Circuit type and constructor
pit_stops is joined to races by raceId. Stops are grouped by circuitType and constructor, using distinct race and driver sets for denominator counts. Duration milliseconds are converted into seconds. The constructor lookup adds a readable name.

### BP2 Q2 — Circuit-level service profile
Pit stops join to races, then to circuits. The group is by circuit identity/name/type; the output includes count, unique races/drivers, stops per race and duration metrics.

All four pipelines are also embedded in assignment2/mongosh/assignment2.js and run automatically in MongoDB 7.0 by GitHub Actions. The JSON and script versions should be kept in sync when changes are made.
