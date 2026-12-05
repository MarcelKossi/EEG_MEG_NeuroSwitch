# Real data: sensitivity analysis without sub-16, EEGNet robustness (run on 5 Dec 2026)

**Why:** the sensitivity analysis of 18 Nov (`2026-11-18_offline_checks.md`) covered the results of 14 Nov only. The EEGNet robustness results (`2026-11-26_deep_robustness_16_subjects.md`) came later. This check extends the same analysis to them, so that the Methods statement "All paired comparisons were repeated without sub-16" holds for every result.
**Script:** `code/pipeline/offline_checks.py`, unchanged, on the files in `results/raw/`. No data or GPU were needed.
**Tests:** two-sided Wilcoxon signed-rank tests, Holm-corrected across the four baselines of each switch, on the 15 remaining subjects. **Metric:** balanced accuracy (%).
**Full output:** `2026-12-04_offline_checks_full_output.md`.

## 1. Consistency with 18 Nov

- The script was run on all experiments at once.
- For the seven experiments already checked on 18 Nov, the output is identical to `2026-11-18_offline_checks_full_output.md`. So is the above-chance test for famous vs unfamiliar.
- This confirms that the files in `results/raw/` are the files the earlier reports were computed from.

## 2. EEGNet, one modality corrupted on 40 % of trials, 15 subjects

**Learned gate vs each baseline** (mean difference in points; wins; Holm p), with the 16-subject values for comparison:

| Condition | vs early fusion | vs late fusion | vs MEG | vs EEG |
|---|---|---|---|---|
| EEG corrupted, 15 subjects | **+1.7** (15/15, 0.0002) | −0.2 (6/15, 1.0) | −0.1 (8/15, 1.0) | +24.8 (15/15, 0.0002) |
| EEG corrupted, 16 subjects | +1.7 (16/16, 0.0001) | −0.2 (7/16, 1.0) | −0.1 (8/16, 1.0) | +25.2 (16/16, 0.0001) |
| MEG corrupted, 15 subjects | **+7.2** (15/15, 0.0002) | −0.2 (6/15, 0.52) | +11.8 (15/15, 0.0002) | +2.7 (11/15, 0.0067) |
| MEG corrupted, 16 subjects | +7.1 (16/16, 0.0001) | −0.2 (6/16, 0.43) | +11.5 (16/16, 0.0001) | +2.7 (12/16, 0.0034) |

**Confidence switch vs late fusion:** +0.2 (8/15, Holm p = 0.42) with EEG corrupted, and −0.1 (8/15, Holm p = 0.80) with MEG corrupted. Neither is significant, as with 16 subjects.

**Group means:** excluding sub-16 lowers them by 0.1 to 0.6 point (for example, late fusion 88.5 → 88.1 and 84.3 → 84.0; learned gate 88.3 → 87.9 and 84.0 → 83.8), because sub-16 is one of the best-decoded participants.

**Sub-16 on its own** (learned gate minus fusion, points):
- EEG corrupted: +1.3 over early fusion, +0.3 over late fusion.
- MEG corrupted: +5.3 over early fusion, −0.2 relative to late fusion.

These go in the same direction as the group.

## 3. Conclusion

- No conclusion of the EEGNet robustness report depends on sub-16. With 15 subjects, the learned gate remains level with late fusion in both corrupted conditions and beats early fusion in every subject.
- With this check, every paired comparison of the paper has been repeated without sub-16, and none changes.
- The 16-subject analysis stays the main analysis; this check is reported as a sensitivity analysis.
