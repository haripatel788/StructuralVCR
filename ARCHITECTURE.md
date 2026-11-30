# StructuralVCR architecture

## Scope
Independent structural evidence comparison prototype inspired by MedVCR, not a reproduction of its neural architecture. No trained model or validated causal inference is claimed.

## Data flow
1. Accept original MixerCSeg JSON damage reports and optional MedCausalX structured hypotheses.
2. Validate report geometry, image identity and missing engineering context.
3. Associate repeated inspections using explicit asset and region identifiers and observation timestamps. Require comparable imaging conditions before interpreting changes.
4. Compare observed damage features across inspections; retain missing values and distinguish pixel-space changes from physical changes.
5. Define hypothetical mechanism scenarios with explicit expected observations, alternatives and required context. These are not generated counterfactual images or identified causal effects.
6. Compare expectations with observed evidence using transparent rules. Return consistent, conflicting or insufficient evidence per hypothesis, with explanations. Never infer a unique cause or certify safety.
7. Export structured results and evaluate software reliability separately from expert-assessed engineering accuracy.

## Planned modules
| Module | Responsibility |
| --- | --- |
| research/structural_evidence.py | Validate and adapt upstream evidence |
| research/temporal_comparison.py | Compare matched inspections |
| research/counterfactuals.py | Represent hypothetical scenarios |
| research/engineering_rules.py | Explicit, reviewable evidence rules |
| research/verification.py | Compare hypotheses with evidence |
| research/evaluation.py | Aggregate outcomes without dropping failures |
| tests/ | Synthetic unit and integration tests |
| scripts/ | Reproducible experiment entrypoints |

## Interfaces
Inspection records will contain asset_id, region_id, observed_at, damage_report and optional imaging/engineering context. Hypotheses will preserve mechanism, supporting_evidence, conflicting_evidence and required_evidence from MedCausalX. Verification results will retain hypothesis identity, evidence references, status, rationale and missing context. Exact schemas will be defined and tested in subsequent steps.

## Validation plan
Use synthetic matched inspections, unchanged and increasing damage examples, missing context, mismatched regions and conflicting hypotheses. Later use registered longitudinal images and expert annotations. Compare image-only reasoning with evidence-assisted reasoning on matched cases. Report schema compliance separately from engineering correctness. No GPU is needed for initial rule-based development.

## Limitations
Pixel coverage depends on segmentation threshold, framing and resolution. Per-image normalized scores are not calibrated probabilities. Temporal association does not establish causation. Rule-based consistency is not visual counterfactual generation or causal verification. Prognosis requires additional longitudinal validation. Original MedVCR implementation availability and licensing remain unresolved.
