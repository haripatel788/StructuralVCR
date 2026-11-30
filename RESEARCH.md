# StructuralVCR — Research development record

## Objective
Develop a CPU-based structural inspection evidence assessment prototype inspired by MedVCR. This is an independent rule-based implementation, not a reproduction of MedVCR or a trained visual reasoning model.

## Architecture
MixerCSeg supplies predicted crack-mask measurements. MedCausalX-inspired reasoning supplies optional diagnostic hypotheses. StructuralVCR combines these with asset, region, timestamp and imaging metadata.

| Module | Responsibility |
|---|---|
| structural_evidence | Validate inspection records and match diagnostic image identifiers |
| temporal_comparison | Compare compatible inspection pairs |
| counterfactuals | Classify hypothetical stable, increasing or decreasing mask coverage using a configurable tolerance |
| engineering_rules | Inventory evidence references for shear, flexure, shrinkage and corrosion |
| verification | Combine temporal scenarios and evidence requirements without establishing causation |
| evaluation | Compare assessments with independently supplied labels |

## Reproducible software checks
Run from the repository root with Python 3:

```bash
python3 -B -m unittest discover -s tests -v
bash -n run_verification.sh
python3 -B -m scripts.run_verification --help
```

Synthetic experiment (choose a new output directory each time):

```bash
bash run_verification.sh --manifest examples/synthetic_manifest.json --output results/demo_02
```

Outputs include assessments.jsonl and summary.json. See the synthetic manifest for the input format.

## Verified development results
At commit 4bfd0f1, the developer's Mac passed 45 unit/integration tests and processed one synthetic experiment with zero failed cases. Comparability and scenario agreement were both 1.0 on that single case. Evidence agreement and causal abstention were null because there were no evidence labels or hypotheses in the experiment. These are software checks, not scientific performance estimates.

## Proposed scientific evaluation
Collect longitudinal inspection pairs with independently reviewed asset identity, registration, imaging protocol, model version, calibration and relevant engineering context. Establish expert annotations independently of system outputs. Select measurement tolerance using repeatability data, not the held-out evaluation set. Split by asset to reduce leakage. Report case counts, failures, comparability agreement, scenario agreement and evidence-status agreement; separately assess unsupported diagnostic claims and expert judgments of usefulness. Compare image-only reasoning with measurement-informed reasoning and the evidence-review layer. Published MedVCR results are contextual references, not directly comparable benchmarks.

## Limitations
- Predicted mask coverage is not physical crack width, severity or structural safety.
- Per-image score normalization is not calibrated confidence and may amplify weak predictions.
- Matching metadata identifiers do not independently establish image registration or comparable imaging conditions.
- Hypothetical measurement scenarios are not generated counterfactual images or causal interventions.
- Engineering rules are preliminary; supplied references are not independently verified.
- Causal abstention is a safeguard, not evidence of diagnostic accuracy.
- Actual upstream model outputs, real longitudinal datasets and expert validation remain pending.

## Next work
Review engineering evidence requirements with the research supervisor; obtain comparable longitudinal inspections; validate upstream GPU inference separately; test real exported reports; estimate measurement repeatability; evaluate on held-out assets. Develop a separate PHATE-Net-inspired progression prototype, distinguishing relative progression from elapsed time and validated prognosis.
