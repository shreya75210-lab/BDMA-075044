# Assignment 2 — Findings and Interpretation

**Execution evidence:** MongoDB 7.0, GitHub Actions run [50054211501](https://github.com/shreya75210-lab/BDMA-075044/actions/runs/50054211501), completed successfully on 17 December 2026. The numerical findings below were read from the committed `outputs/mongosh_results.txt`.

## BP1 — Constructor Reliability Risk

### Q1: Overall constructor reliability

Fourteen constructors met the minimum threshold of 100 actual starts.

| Constructor | Actual starts | DNFs | DNF rate |
|---|---:|---:|---:|
| Toro Rosso | 204 | 47 | **23.04%** |
| Renault | 198 | 41 | 20.71% |
| Sauber | 161 | 32 | 19.88% |
| Aston Martin | 271 | 45 | 16.61% |
| Williams | 506 | 78 | 15.42% |
| Ferrari | 507 | 56 | 11.05% |
| Mercedes | 512 | 31 | **6.05%** |

Toro Rosso has the highest DNF rate in the eligible overall sample, while Mercedes has the lowest. Mercedes also has a much larger start denominator, so the comparison should use both percentage and count.

### Q2: Seasonal constructor reliability

The seasonal pipeline returned 122 constructor-season groups meeting the minimum of 20 actual starts. The highest five DNF rates were:

| Season | Constructor | Actual starts | DNFs | DNF rate |
|---:|---|---:|---:|---:|
| 2026 | Aston Martin | 46 | 22 | **47.83%** |
| 2015 | Lotus | 38 | 15 | **39.47%** |
| 2026 | Cadillac | 45 | 16 | **35.56%** |
| 2017 | McLaren | 38 | 13 | **34.21%** |
| 2015 | McLaren | 36 | 12 | **33.33%** |

The seasonal comparison shows why an overall average is not enough: reliability varies by constructor and year. The 2026 Aston Martin result is particularly high, but it should be investigated using race-level and component-level evidence before attributing a cause.

## BP2 — Dependence on the Leading Driver

The points-concentration pipeline returned 122 constructor-season groups meeting both conditions: at least 30 team starts and at least two participating drivers. Four groups had zero team GP points, so their points share is correctly returned as null rather than dividing by zero.

- Eight of the 122 groups had a 100% leading-driver share.
- Eleven groups had a share of at least 90%.
- The highest share below 100% was Williams in 2023: Alexander Albon scored 25 of the team's 26 GP points, a **96.15%** share.
- Red Bull in 2025 is a high-volume example: Max Verstappen scored **389 of 410** team GP points, a **94.88%** share, across 48 team starts and three participating drivers.
- Alpine in 2025 recorded a 100% share, but the team total was only 20 points; Pierre Gasly scored all 20, while the other two participating drivers scored zero.

These examples show why points share should always be read alongside team points and starts. A 100% share can arise from a low-scoring season and does not automatically imply strong overall performance.

## Recommendations

1. Use high DNF-rate constructor-seasons as a shortlist for engineering review. Investigate race incidents, component changes and reliability records before concluding that a technical weakness caused the DNFs.
2. Review both DNF percentage and actual-start denominator. Small eligible samples can produce volatile percentages.
3. Use leading-driver share as a team-balance and resilience indicator. High concentration may create exposure if the leading driver is unavailable, but it can also reflect a low team-points total or changes in the driver line-up.
4. Combine these metrics with points, qualifying, pit-stop, incident and component data before making operational decisions.

## Limitations

DNF does not prove mechanical failure or establish team responsibility. Constructor names are not consolidated across historical rebrands. Points concentration is not a standalone measure of driver skill: car competitiveness, reliability, strategy, substitutions and race circumstances affect the result. The points calculation uses Grand Prix race-result points only and excludes sprint points.

**Evidence location:** [MongoDB execution transcript](../outputs/mongosh_results.txt) · [Dataset profile](../outputs/dataset_profile.json) · [Pipeline guide](../queries/README.md)
