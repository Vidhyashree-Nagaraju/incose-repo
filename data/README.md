# Reference Scenario

## aerospace_defects_case_study.csv

A 140-defect reference scenario modeling a 320-hour verification campaign for a safety-critical aerospace software system. The scenario is generated from the documented process implemented in `src/scenario.py`, so every semantic attribute carries known ground truth and the full campaign can be regenerated or re-drawn with different seeds. This is what makes the scenario useful: framework outputs can be checked against the exact structure that produced the data, which is not possible with operational datasets.

## Generative process

Defect discovery times follow a Goel-Okumoto NHPP with design parameters a = 130 expected defects and baseline rate b = 0.030 per hour. Five context windows representing integration activities and phase transitions are embedded in the timeline:

| Window | Interval (h) | Severity / Complexity | Interpretation |
|---|---|---|---|
| 1 | 30–70 | Critical / High | Navigation subsystem integration |
| 2 | 110–140 | Major / High | System-level stress testing |
| 3 | 160–175 | Critical / Low | Configuration-change regression |
| 4 | 205–235 | Major / Low | Acceptance testing |
| 5 | 250–300 | Critical / High | Final integration (late build) |

Within windows, the effective discovery rate is modulated by severity s ∈ {0, 1, 2} and complexity c ∈ {0, 1} through b_eff = b · exp(−0.9 s − 0.6 c), reproducing the slowdown observed when severe or analytically difficult defects are under investigation. Outside windows, all defects are minor.

Attribute assignment follows the campaign structure: subsystems are drawn as Navigation 25%, Control 20%, Communications 25%, Power 15%, Thermal 15%; fault classes depend on test phase (logic errors dominate unit testing, interface mismatches dominate integration, timing and resource issues dominate system testing); recurrence simulates imperfect debugging at an 8% rate with references to earlier defects; fix complexity follows Beta(2,5), Beta(3,3), and Beta(5,2) for minor, major, and critical defects; test phases partition the timeline at 80, 160, and 260 hours; integration markers flag defects within ±5 hours of any window boundary.

## Columns

| Column | Description |
|---|---|
| `defect_id` | Sequential identifier |
| `discovery_time` | Hours into the campaign |
| `severity`, `severity_label` | 0 Minor, 1 Major, 2 Critical |
| `subsystem`, `subsystem_id` | Affected system component |
| `fault_class`, `fault_class_id` | Logic, Interface, Timing, Resource, Configuration |
| `recurrence`, `recurrence_ref` | Reappearance flag and referenced defect |
| `fix_complexity` | Normalized debugging-effort proxy in [0, 1] |
| `test_phase`, `test_phase_id` | Unit, Integration, System, Acceptance |
| `integration_marker` | Within ±5 h of a context-window boundary |
| `window_id` | Active context window (0 = baseline) |
| `complexity` | Window complexity indicator |
| `confidence` | Attribute confidence (1.0 by construction here) |
| `description` | Defect narrative used for LLM extraction |

## Summary statistics

| Property | Value |
|---|---|
| Defects | 140 |
| Campaign length | 320 hours |
| Severity mix | 90 Minor / 17 Major / 33 Critical |
| Recurrent defects | 10 (7.1%) |
| Near-integration defects | 42 (30.0%) |

To draw new instances of the scenario:

```
python experiments/run_generate_scenario.py --seed 11
```
