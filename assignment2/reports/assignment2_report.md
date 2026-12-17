# Formula 1 Constructor Performance Analysis Using MongoDB

**Individual Assignment 2**  
**Student:** Shreya Khandelwal  
**Roll Number:** 075044  
**Institution:** FORE School of Management  
**Programme:** PGDM (Big Data Analytics)  
**Execution date:** 17 December 2026

---

## Executive Summary

This assignment uses the F1DB Formula 1 dataset for the 2015–2026 seasons, comprising nine MongoDB collections and 27,848 documents. The analysis focuses on two management questions: constructor reliability risk and dependence on the leading driver.

Three aggregation pipelines were executed successfully against MongoDB 7.0. The overall constructor comparison returned 14 eligible constructors. Toro Rosso had the highest DNF rate (23.04%, 47 DNFs in 204 starts), while Mercedes had the lowest (6.05%, 31 in 512). The seasonal pipeline returned 122 eligible constructor-season groups; Aston Martin's 2026 DNF rate was highest at 47.83% (22 in 46 starts).

The points-concentration analysis returned 122 eligible constructor-season groups. Red Bull's 2025 points were highly concentrated in Max Verstappen, who earned 389 of 410 Grand Prix points (94.88%). Eight groups had 100% shares, but several of these had very small team points totals, demonstrating why absolute points and starts must be read alongside percentages.

## 1. Dataset and Database Design

### 1.1 Source and scope

- **Dataset:** F1DB Formula 1 Database, release `v2026.23.0`.
- **Licence:** Creative Commons Attribution 4.0 International (CC BY 4.0).
- **Scope:** 2015–2026 inclusive.
- **Source:** [F1DB GitHub repository](https://github.com/f1db/f1db).
- **Processed files:** [2015–2026 processed subset](https://github.com/YashAhlawat07/FORE-BDMA-F1-Performance-Analytics/tree/main/data/processed/2015-2026).

### 1.2 Collections

| Collection | Documents | Purpose |
|---|---:|---|
| circuits | 33 | Circuit reference data |
| constructors | 23 | Constructor reference data |
| drivers | 59 | Driver reference data |
| constructor_standings | 2,599 | Constructor championship standings |
| driver_standings | 5,364 | Driver championship standings |
| pit_stops | 9,117 | Recorded pit stops |
| qualifying_results | 5,190 | Qualifying outcomes |
| race_results | 5,207 | Driver race entries and results |
| races | 256 | Grand Prix event records |
| **Total** | **27,848** | |

The central analysis collection is `race_results`. It connects to `constructors` and `drivers` using their IDs. The queries use `$lookup` to add readable names while retaining source IDs as grouping keys.

## 2. Business Problem 1 — Constructor Reliability Risk

### 2.1 Business objective

A constructor team principal or reliability engineering manager needs to identify teams and seasons that may require further reliability investigation. A full-period rate can hide season-level changes; therefore, the assignment uses one overall query and one seasonal query.

### 2.2 Metric definitions

- **Actual starts:** entries excluding DNS (Did Not Start) and DNP (Did Not Participate).
- **DNF count:** entries with `positionText = "DNF"`.
- **DNF rate:** DNF count divided by actual starts, multiplied by 100.
- **Classified finish:** an entry with a numeric finishing position.
- **Classified-finish rate:** classified finishes divided by actual starts, multiplied by 100.
- DSQ and NC are reported separately and are not re-labelled as DNF.

The overall query includes constructors with at least 100 actual starts. The seasonal query includes constructor-season groups with at least 20 actual starts.

### 2.3 Pipeline design

**Q1 — Overall constructor reliability**

The pipeline first creates numeric status flags in `$set`, then aggregates them by constructor in `$group`. A minimum-volume `$match` is applied, and a correlated `$lookup` brings in constructor details. The final projection calculates DNF and classified-finish percentages.

**Q2 — Seasonal constructor reliability**

The pipeline filters the year range and required grouping key, creates compact status flags in `$project`, and aggregates by season and constructor. After applying the minimum-start condition, it calculates DNF rate and uses `$setWindowFields` with `$rank` to rank constructors within each season. This is a different aggregation structure from Q1 and gives a year-by-year comparison.

### 2.4 Results

Fourteen constructors met the overall threshold.

| Constructor | Actual starts | DNFs | DNF rate |
|---|---:|---:|---:|
| Toro Rosso | 204 | 47 | **23.04%** |
| Renault | 198 | 41 | 20.71% |
| Sauber | 161 | 32 | 19.88% |
| Aston Martin | 271 | 45 | 16.61% |
| Williams | 506 | 78 | 15.42% |
| Haas | 470 | 72 | 15.32% |
| McLaren | 504 | 68 | 13.49% |
| Alfa Romeo | 208 | 26 | 12.50% |
| AlphaTauri | 163 | 20 | 12.27% |
| Alpine | 272 | 33 | 12.13% |
| Red Bull | 510 | 61 | 11.96% |
| Force India | 161 | 19 | 11.80% |
| Ferrari | 507 | 56 | 11.05% |
| Mercedes | 512 | 31 | **6.05%** |

The seasonal pipeline returned 122 eligible groups. The five highest DNF rates were:

| Season | Constructor | Starts | DNFs | DNF rate |
|---:|---|---:|---:|---:|
| 2026 | Aston Martin | 46 | 22 | **47.83%** |
| 2015 | Lotus | 38 | 15 | **39.47%** |
| 2026 | Cadillac | 45 | 16 | **35.56%** |
| 2017 | McLaren | 38 | 13 | **34.21%** |
| 2015 | McLaren | 36 | 12 | **33.33%** |

### 2.5 Interpretation

Toro Rosso has the highest overall DNF rate among constructors meeting the threshold, whereas Mercedes has the lowest. The seasonal results reveal additional variation. For example, Aston Martin's 2026 result is much higher than its overall-period rate. This supports examining reliability by year rather than relying only on a combined figure.

These figures are diagnostic indicators, not explanations. A DNF can have multiple causes, and the dataset does not by itself establish mechanical failure or team responsibility.

## 3. Business Problem 2 — Dependence on the Leading Driver

### 3.1 Business objective

A constructor team principal or sporting director may want to know whether a season's Grand Prix points are heavily dependent on one driver. High concentration can create competitive exposure if that driver is unavailable or underperforms.

### 3.2 Metric definitions

- **Driver GP points:** sum of Grand Prix `points` for a driver-constructor-season; null points are treated as zero for summation.
- **Driver actual starts:** entries excluding DNS and DNP.
- **Participating driver:** a driver with at least one actual start for that constructor in that season.
- **Team GP points:** sum of points earned by participating drivers only.
- **Leading-driver share:** leading participating driver's points divided by team GP points, multiplied by 100.
- **Points gap:** leading driver's points minus the lowest participating driver's points.

Only constructor-seasons with at least 30 team starts and two participating drivers are included. Sprint points are excluded.

### 3.3 Pipeline design

The first `$group` aggregates points and starts by driver, constructor and season. Drivers with zero actual starts are removed. A second `$group` creates constructor-season totals and uses MongoDB's `$top` accumulator to select the leading and lowest-scoring participating drivers. The query then joins constructor and leading-driver names, calculates the share and points gap, and sorts the results.

This differs from a sort-then-`$first` approach: `$top` directly selects the relevant driver records inside the grouping stage.

### 3.4 Results

The pipeline returned 122 eligible constructor-season groups. Four groups had zero team GP points, so the share was returned as null. Eight groups had a 100% share and eleven had a share of at least 90%.

| Season | Constructor | Leading driver | Driver points | Team points | Share |
|---:|---|---|---:|---:|---:|
| 2023 | Williams | Alexander Albon | 25 | 26 | **96.15%** |
| 2025 | Red Bull | Max Verstappen | 389 | 410 | **94.88%** |
| 2017 | Toro Rosso | Carlos Sainz Jr. | 48 | 53 | **90.57%** |

The 100% results should be interpreted with volume in mind. For example, Alpine in 2025 had a 100% share because Pierre Gasly scored all 20 of the team's points; two other participating drivers scored zero. That result is very different in scale from Red Bull's 94.88% share of 410 points in 2025.

### 3.5 Interpretation

The metric identifies where points are concentrated rather than measuring driver skill in isolation. A high share can occur because the lead driver scores very well, because a teammate scores very little, or both. Reviewing team points and starts alongside the share helps avoid misleading conclusions.

## 4. Recommendations

1. Treat high DNF-rate constructor-seasons as a shortlist for deeper engineering investigation. Check race incidents, component changes, reliability reports and operating conditions before deciding on corrective action.
2. Compare DNF rates with their actual-start denominators and absolute DNF counts.
3. Review seasons with highly concentrated driver points for team resilience, driver succession and contingency planning.
4. Do not interpret a high points share without considering the team's absolute points total, number of participating drivers and starts.
5. Combine these findings with pit-stop, qualifying, incident and component data before making operational decisions.

## 5. Limitations

- DNF is an observed race status; it does not prove mechanical failure or identify the responsible team component.
- Constructor names are kept as coded in the source and are not consolidated across historical rebrands.
- Driver points are affected by car competitiveness, team strategy, reliability, substitutions and race circumstances.
- The leading-driver share uses Grand Prix points only; sprint points are excluded.
- Zero-point team seasons have an undefined share and are reported as null.
- Minimum sample thresholds reduce very small groups but do not remove differences in season length or operating conditions.

## 6. Execution and Reproducibility

The source data validation and all three aggregation pipelines were executed successfully against MongoDB 7.0 through GitHub Actions on 17 December 2026.

- [Successful workflow run](https://github.com/shreya75210-lab/BDMA-075044/actions/runs/50054211501)
- [MongoDB execution transcript](../outputs/mongosh_results.txt)
- [Dataset quality profile](../outputs/dataset_profile.json)
- [Business problem definitions](../docs/business_problems_and_metrics.md)
- [Pipeline stage guide](../queries/README.md)

Run locally from the repository root:

```bash
python assignment2/scripts/prepare_f1_data.py
python -m pip install pymongo
python scripts/import_datasets.py
mongosh "mongodb://localhost:27017/F1_analytics_2015-2026" assignment2/mongosh/assignment2.js
```

## 7. Conclusion

The analysis shows meaningful variation in constructor DNF rates across both the overall period and individual seasons. It also identifies constructor-seasons where points are concentrated in one driver. These measures can help prioritise further review and planning, provided they are interpreted alongside the underlying counts, sample sizes and limitations.

## AI-use Disclosure

An AI assistant helped draft aggregation pipelines and explanatory documentation. The student is responsible for reviewing the F1DB source and licence, reproducing the queries, validating the outputs and being able to explain every stage, metric, denominator, threshold and limitation.
