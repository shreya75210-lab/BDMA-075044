# Assignment 2 — Business Problems and Metrics

**Dataset:** F1DB Formula 1 Database, release v2026.23.0; processed seasons 2015–2026; CC BY 4.0.  
**MongoDB database:** `F1_analytics_2015-2026`  
**Primary analysis collection:** `race_results`

## BP1 — Constructor Reliability Risk

**Stakeholder:** Constructor team principal and reliability engineering manager.  
**Decision supported:** Identify constructors and seasons that merit closer reliability investigation.

**Population and grain:** One driver race-result entry; results are grouped first by constructor overall, then by constructor-season.

**Fields:** `constructorId`, `year`, `positionText`, `positionNumber`. Constructor labels are joined from `constructors` using `constructors.id`.

**Metric definitions**

- **Race entries:** all race-result documents for the constructor.
- **Actual starts:** entries excluding `DNS` (Did Not Start) and `DNP` (Did Not Participate).
- **DNF count:** entries with `positionText = "DNF"`.
- **DNF rate (%):** DNF count ÷ actual starts × 100.
- **Classified finishes:** entries with a numeric `positionNumber`.
- **Classified-finish rate (%):** classified finishes ÷ actual starts × 100.
- **DSQ** (disqualified) and **NC** (not classified) are reported separately and are not re-labelled as DNF.

**Query thresholds**

- Overall comparison: at least 100 actual starts per constructor.
- Seasonal comparison: at least 20 actual starts per constructor-season.

**Why two views?** The overall view highlights persistent differences across the whole period, while the seasonal view reveals short-term changes that can be hidden by an overall average. BP1 Q2 ranks each eligible constructor within its season.

**Limitations:** DNF is an observed race status, not proof of mechanical failure, design fault or team responsibility. Constructor identities remain as defined in the source; historic rebrands are not combined. The start thresholds reduce small-sample distortion but do not make the groups identical in size or conditions.

## BP2 — Dependence on the Leading Driver

**Stakeholder:** Constructor team principal and sporting director.  
**Decision supported:** Assess whether a constructor's season points total is concentrated heavily in one driver.

**Population and grain:** Driver-constructor-season combinations from Grand Prix race-result entries, 2015–2026.

**Fields:** `year`, `constructorId`, `driverId`, `points`, `positionText`. Driver and constructor labels are joined from their respective reference collections.

**Metric definitions**

- **Driver GP points:** sum of the driver's `points` for that constructor and season; null points are treated as zero for summation.
- **Driver actual starts:** entries excluding `DNS` and `DNP`.
- **Participating driver:** a driver with at least one actual start for that constructor in that season.
- **Team GP points:** sum of GP points from participating drivers only.
- **Leading-driver share (%):** highest participating driver's GP points ÷ team GP points × 100.
- **Points gap:** leading participating driver's points minus the lowest participating driver's points.

**Query thresholds:** at least 30 team starts and at least two participating drivers in a constructor-season. The pipeline uses `$top` to identify the leading and lowest-scoring drivers. Driver ID ascending is used as a deterministic tie-breaker for equal point totals.

**Limitations:** A high share indicates concentration, not superior individual skill or causation. A driver's contribution is affected by car performance, reliability, team strategy, injuries, substitutions and race circumstances. Only Grand Prix points are counted; sprint points are excluded. A share is undefined (null) when team GP points are zero.
