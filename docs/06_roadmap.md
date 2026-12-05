# 06: Roadmap, decisions, risks

_Updated 4 Dec 2026. All planned experiments are complete; the manuscript is in preparation for the Journal of Computational Neuroscience._

## 1. Experiments: status

| # | Experiment | Status | Results |
|---|---|---|---|
| 1 | Feasibility simulation (head model, 16 simulated subjects) | Done (2 Nov) | `results/feasibility_simulation/` |
| 2 | Download and preprocessing of ds000117 (16 subjects; 13,537 / 14,157 trials kept) | Done (13–14 Nov) | `results/raw/preprocessing/` |
| 3 | Classical (LDA) benchmark, 2 tasks × 16 subjects | Done (14 Nov) | `results/real_data/2026-11-14_classical_16_subjects.md` |
| 4 | Deep (EEGNet) benchmark, faces vs scrambled × 16 subjects | Done (14 Nov) | `results/real_data/2026-11-14_deep_and_robustness_16_subjects.md` |
| 5 | Robustness: EEG or MEG corrupted on 20 % / 40 % of trials (LDA, faces vs scrambled) | Done (14 Nov) | same report as 4 |
| 6 | Related work 2025–2026 | Done (14 Nov) | `docs/07_related_work_2025-2026.md` |
| 7 | Offline checks: all comparisons without sub-16; above-chance test for famous vs unfamiliar | Done (18 Nov; extended to the EEGNet robustness conditions on 5 Dec) | `results/real_data/2026-11-18_offline_checks.md`, `results/real_data/2026-12-04_offline_checks.md` |
| 8 | Robustness with EEGNet experts: EEG or MEG corrupted on 40 % of trials, faces vs scrambled | Done (20–26 Nov) | `results/real_data/2026-11-26_deep_robustness_16_subjects.md` |

## 2. Out of scope for this paper (future work)

These were decided against to keep the experiments strictly to what the paper needs (14 Nov):

- **Cross-subject validation** (`cross_subject.py`): the code is written but has not been run.
- **EEGNet on famous vs unfamiliar**: on this task all classical methods are above chance, but only by 3–7 points.
- **Source-level interpretability** (MRI-based orientation and depth of the generators).
- **Second dataset** (Cogitate MEG-EEG, 2026) for generalisation.
- **Real sensor failures** instead of synthetic corruption.

## 3. Next steps

| # | Step | Status |
|---|---|---|
| 1 | Decide the target venue and format of the paper | Decided (4 Dec): *Journal of Computational Neuroscience* (Springer) |
| 2 | Paper outline, to be validated by the supervisor | To do |
| 3 | Figures: main accuracy figure (LDA vs EEGNet), robustness figure, gate-choice figure | To do |
| 4 | Writing: Methods (full draft: `docs/04_methods.md`, 18 Nov), Results, Discussion, Introduction | Methods drafted |
| 5 | Sensitivity check without sub-16 | Done (18 Nov) for the 14 Nov results: no conclusion changes. EEGNet robustness conditions: done (5 Dec), no conclusion changes (`results/real_data/2026-12-04_offline_checks.md`) |
| 6 | Deep literature review: candidate list under review, then `docs/08_literature_review.md` | In progress: the supervisor is reviewing the candidates (4 Dec) |
| 7 | Name of the method and title of the paper | Name kept: **NeuroSwitch** (4 Dec). Proposed title, to be confirmed by the supervisor: *NeuroSwitch: when to trust EEG, MEG, or both? Trial-wise modality switching for robust simultaneous M/EEG decoding* |
| 8 | Framing of the robustness result | Decided (4 Dec): "With LDA experts, the NeuroSwitch learned gate outperforms every fixed strategy when one modality is degraded. With EEGNet experts, it matches the best fixed strategy (late fusion) and outperforms early fusion and the single modalities. Across both decoders, it is the only method that never falls significantly below the best fixed strategy in any degraded condition." README updated |

## 4. Points to report in the paper

- **Sub-16:** 24.4 % of trials rejected, with no bad channels detected.
- **Sub-03:** 12 MEG sensors reconstructed by SSS in run 6.
- **Metric:** ROC-AUC is not comparable between switches and single models, because a switch mixes the probability scales of different experts. Balanced accuracy is therefore the primary metric.
- **Deep learned gate:** it is trained on a single validation run (about 145 trials), which probably explains why it falls below the confidence switch.
- **Pipeline correction v1.2:** an indexing error in the inner cross-validation was found and corrected before the group analysis. All reported switch results use v1.2.
- **EEGNet robustness:** late fusion is robust to a corrupted modality with EEGNet experts, unlike with LDA experts. The learned gate is level with late fusion (−0.2 point, n.s., in both conditions) and beats early fusion (+1.7 and +7.1 points).
- **GPU non-determinism:** the expert of the intact modality is retrained in each robustness condition. With identical data and seeds, the MEG expert differed slightly from the clean run in 5 of 16 subjects (up to 1.4 points; group mean 88.4 vs 88.3), probably because GPU computations were not forced to be deterministic.

## 5. Risks

| Risk | Mitigation |
|---|---|
| Reviewers ask for generalisation beyond one dataset | State it as a limitation; name Cogitate as the next dataset |
| Reviewers question synthetic corruption | Describe the corruption model precisely; propose real sensor failures as future work |
| Files on the server's temporary storage deleted (~30 days) | All result files are already synced to this repository; the raw data can be re-downloaded from OpenNeuro |
| Reviewers note that, with EEGNet experts, the switch does not beat late fusion under corruption | Report both expert types in full, with the framing agreed on 4 Dec (LDA result as the main result; EEGNet as confirmation) |
| Scope of the journal: methodology papers must yield computational or biological insight | Introduction and Discussion emphasise what the method shows about the information carried by EEG and MEG, not only accuracy |
