# Assignment 2 — F1DB Data Dictionary and Relationships

## Scope and provenance

F1DB Formula 1 Database, release v2026.23.0, processed subset 2015–2026 inclusive. Primary source: https://github.com/f1db/f1db (CC BY 4.0). The exact processed CSV subset was copied from https://github.com/YashAhlawat07/FORE-BDMA-F1-Performance-Analytics/tree/main/data/processed/2015-2026. The nine source CSVs are retained in data/raw.

## Collection inventory

| MongoDB collection | Source CSV | Row count | Record meaning |
|---|---|---:|---|
| circuits | f1db-circuits.csv | 33 | Circuit master data |
| constructors | f1db-constructors.csv | 23 | Constructor master data |
| drivers | f1db-drivers.csv | 59 | Driver master data |
| constructor_standings | f1db-races-constructor-standings.csv | 2,599 | Constructor championship position after a Grand Prix |
| driver_standings | f1db-races-driver-standings.csv | 5,364 | Driver championship position after a Grand Prix |
| pit_stops | f1db-races-pit-stops.csv | 9,117 | One recorded pit stop event |
| qualifying_results | f1db-races-qualifying-results.csv | 5,190 | One driver's qualifying result at a Grand Prix |
| race_results | f1db-races-race-results.csv | 5,207 | One driver's Grand Prix entry/result |
| races | f1db-races.csv | 256 | Grand Prix event metadata |
| **Total** | | **27,848** | |

## Entity relationships

    circuits (1) <----- (many) races (1) -----> (many) race_results
                              |                           |
                              |                           +---- drivers
                              |                           +---- constructors
                              |
                              +---- pit_stops
                              +---- qualifying_results
                              +---- driver_standings
                              +---- constructor_standings

| Relationship key | Join |
|---|---|
| races.id | race_results.raceId, qualifying_results.raceId, pit_stops.raceId, driver_standings.raceId, constructor_standings.raceId |
| drivers.id | race_results.driverId, qualifying_results.driverId, pit_stops.driverId, driver_standings.driverId |
| constructors.id | race_results.constructorId, qualifying_results.constructorId, pit_stops.constructorId, constructor_standings.constructorId |
| circuits.id | races.circuitId |

## Fields used in the new query pipelines

### qualifying_results
- `raceId`: Grand Prix key; BSON integer.
- `year`: season year; BSON integer.
- `driverId`, `constructorId`: reference keys; strings.
- `positionNumber`: qualifying rank; integer when recorded, null when not classified/available.

### race_results
- `raceId`, `year`, `driverId`, `constructorId`: event, season and entity keys.
- `positionNumber`: classified race finish position; integer or null.
- `positionText`: result/status text; special statuses remain strings.
- `points`: Grand Prix points; numeric or null.

### pit_stops
- `raceId`, `driverId`, `constructorId`: keys used to connect pit-stop event with race and participants.
- `stop`: stop sequence number.
- `lap`: lap when the stop occurred.
- `time`: recorded service duration display string.
- `timeMillis`: recorded service duration in milliseconds; converted to seconds by dividing by 1,000.

### races and circuits
- `races.id`: event key.
- `races.circuitId`: circuit master key.
- `races.circuitType`: source-coded circuit classification (e.g. RACE or STREET).
- `circuits.id`, `circuits.name`: circuit identity and display name.

## Type handling

The source CSVs are preserved without edits. During import, empty cells become BSON null, true/false values become booleans, integer-like values become integers, decimal values become doubles, and other values remain strings. This lets aggregation stages perform numeric comparisons and calculations without treating number strings as text.
