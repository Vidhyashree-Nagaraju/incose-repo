# A Hybrid LLM-SRGM Framework for AI-Enabled Reliability Assessment in Safety-Critical Software Systems

Code, reference scenario, and results for our INCOSE IS 2026 submission.

**Shrenik Jadhav, Caleb Stone, Vidhyashree Nagaraju**

Software reliability growth models have guided verification campaigns for four decades, but they share a blind spot: every defect is just a timestamp. A non-homogeneous Poisson process sees defect number 47 and defect number 48 as identical events, even if one is a cosmetic logging typo and the other is a critical navigation fault that resurfaced after a failed fix. In safety-critical programs the information that distinguishes them exists, but it lives in defect narratives, test logs, and review comments, formats that classical models cannot read.

This framework uses a large language model as the missing translation layer. The LLM reads each defect narrative and emits a structured semantic record: severity, fault class, subsystem, recurrence, fix complexity, test phase, integration markers, and a confidence score. Those attributes do not replace the reliability model. They sit alongside it, turning a single aggregate discovery curve into a set of context-aware views that show where defects concentrate, which fixes did not hold, and when shifts in the discovery rate line up with real lifecycle events.

![Framework architecture](results/figures/framework_architecture.png)

## What the context layer reveals

The repository includes a fully specified 140-defect reference scenario modeling a 320-hour aerospace verification campaign across five subsystems (Navigation, Control, Communications, Power, Thermal), with five integration and test events embedded in the timeline. Because the scenario is generated from a documented process (`src/scenario.py`), every semantic attribute has known ground truth, which makes it possible to check exactly what each layer of the framework recovers.

Fitting a classical Goel-Okumoto model to the aggregate discovery times gives a poor summary of this campaign:

```
Goel-Okumoto MLE: a = 211.9, b = 0.0034
Estimated remaining defects: 71.9
```

The estimated total is inflated by 60% and the detection-rate parameter is an order of magnitude off, because the aggregate curve mixes regimes the model assumes away. Stratifying by the LLM-extracted severity attribute recovers the structure the aggregate view hides:

| Severity | n | â | b̂ | Estimated remaining |
|---|---|---|---|---|
| Minor | 90 | 122.4 | 0.0042 | 32.4 |
| Major | 17 | 94.4 | 0.0006 | 77.4 |
| Critical | 33 | 56.3 | 0.0028 | 23.3 |

The critical-defect curve is nowhere near saturation while minor defects are largely exhausted, an actionable distinction invisible in the combined fit. The same pattern repeats across the other context dimensions:

- Subsystem composition: Control carries the highest critical share (34.5%) despite not having the most defects, and Communications contributes the most critical defects in absolute terms.
- Integration alignment: 30% of all defects fall within 5 hours of an integration event boundary, confirming that discovery-rate changepoints track planned lifecycle activity rather than random drift.
- Recurrence: 7.1% of discoveries reference previously resolved defects, and half of the recurrent defects are critical, a direct signal of imperfect debugging concentrated where it matters most.
- Trend by phase: Laplace factors swing from +1.02 (unit testing, reliability decay as coverage expands) to −3.01 (system testing, genuine reliability growth), a transition no single aggregate trend statistic can express.

Figures for each analysis are in [results/figures](results/figures).

## Repository layout

```
├── data/
│   ├── aerospace_defects_case_study.csv   140-defect reference scenario
│   └── README.md                          scenario card and provenance
├── src/
│   ├── scenario.py        documented generative model for the case study
│   ├── extraction.py      LLM semantic extraction (GPT-4 Turbo, JSON schema)
│   ├── srgm.py            Goel-Okumoto MLE, Laplace trend, NHPP utilities
│   └── analysis.py        severity, subsystem, recurrence, changepoint views
├── experiments/
│   ├── run_srgm_fit.py            aggregate NHPP fit
│   ├── run_severity_analysis.py   severity-stratified fits
│   ├── run_subsystem_analysis.py  composition and integration alignment
│   ├── run_recurrence_analysis.py debugging quality and phase trends
│   └── run_generate_scenario.py   draw new scenario instances
└── results/
    └── figures/                   paper figures
```

## Setup

```bash
git clone https://github.com/<user>/hybrid-llm-srgm.git
cd hybrid-llm-srgm
pip install -r requirements.txt
```

All analyses run offline against the included scenario:

```bash
cd experiments
python run_srgm_fit.py
python run_severity_analysis.py
python run_subsystem_analysis.py
python run_recurrence_analysis.py
```

New scenario instances with different seeds:

```bash
python run_generate_scenario.py --seed 11
```

## The semantic extraction schema

The extraction layer (`src/extraction.py`) prompts GPT-4 Turbo at temperature 0.2 for a fixed JSON record per defect narrative. Responses are validated against the schema; invalid outputs trigger re-prompting and persistent failures are flagged for manual review rather than silently imputed.

| Attribute | Range | Reliability role |
|---|---|---|
| severity | {0, 1, 2} | stratified growth curves, prioritization |
| fault_class | Logic, Interface, Timing, Resource, Configuration | phase-dependent discovery patterns |
| recurrence | {0, 1} + reference id | imperfect-debugging detection |
| subsystem | 5 system components | heterogeneous defect density |
| fix_complexity | [0, 1] | resolution-effort weighting |
| test_phase | Unit, Integration, System, Acceptance | trend segmentation |
| integration_marker | {0, 1} | changepoint candidates |
| confidence | [0, 1] | selective human oversight |

Extracted attributes are linguistic inferences from narrative text, not direct measurements. Their quality is bounded by the completeness and consistency of the underlying defect descriptions, which is why the confidence score and manual-review path are part of the schema rather than an afterthought.

## Scope

This work demonstrates the conceptual behavior of the framework under controlled conditions where ground truth is fully known. The reference scenario models realistic aerospace verification dynamics, including severity-dependent discovery slowdowns, phase-correlated fault classes, and imperfect debugging, but it is a demonstration instrument, not an operational dataset. Validation on operational defect data from industrial programs is the immediate next step, and the extraction schema and analysis code here are written to transfer to that setting unchanged.

## Citation

```bibtex
@article{jadhav2026hybridsrgm,
  title     = {A Hybrid LLM-SRGM Framework for AI-Enabled Reliability Assessment in Safety-Critical Software Systems},
  author    = {Jadhav, Shrenik and Stone, Caleb and Nagaraju, Vidhyashree},
  journal   = {INCOSE International Symposium},
  volume    = {36},
  number    = {1},
  pages     = {426--439},
  year      = {2026},
  publisher = {Wiley},
  doi       = {10.1002/iis2.70141},
  url       = {https://incose.onlinelibrary.wiley.com/doi/abs/10.1002/iis2.70141}
}
```

## License

MIT
