#!/usr/bin/env python
"""Figures 3, 4 and 5 and tables 2 and 3 of the manuscript.

Every number is read from the per-participant result files in results/raw/
(faces vs scrambled faces, 16 participants). Nothing is recomputed from EEG/MEG data.

Outputs
  figures/fig3_clean_accuracy.pdf   balanced accuracy on clean data, per participant
  figures/fig4_robustness.pdf       accuracy under corruption and NeuroSwitch minus the best fixed strategy
  figures/fig5_gate_choices.pdf     share of test trials sent to each expert
  tables/table2_balanced_accuracy.tex   mean (SD) balanced accuracy, every method and condition
  tables/table3_neuroswitch_vs_fixed.tex NeuroSwitch minus each fixed strategy, wins, Holm-corrected Wilcoxon p

Usage (from the repository root):
  python code/figures/fig3_5_and_tables.py
"""
import json
import pathlib
import sys

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402
from scipy.stats import t as t_dist, wilcoxon  # noqa: E402

REPO = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[2]
RAW = REPO / "results" / "raw"
FIG = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else REPO / "figures"
TAB = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else REPO / "tables"
FIG.mkdir(parents=True, exist_ok=True)
TAB.mkdir(parents=True, exist_ok=True)

SUBJECTS = range(1, 17)
METHODS = ["EEG", "MEG", "Early fusion", "Late fusion",
           "Switch: confidence", "Switch: subject-level", "Switch: learned gate"]
FIXED = METHODS[:4]
GATE = "Switch: learned gate"
CONDITIONS = {  # (experts, condition) -> result folder
    ("LDA", "Clean"): "classical", ("LDA", "EEG 20 %"): "robust_eeg_0.2", ("LDA", "EEG 40 %"): "robust_eeg_0.4",
    ("LDA", "MEG 20 %"): "robust_meg_0.2", ("LDA", "MEG 40 %"): "robust_meg_0.4",
    ("EEGNet", "Clean"): "deep", ("EEGNet", "EEG 40 %"): "deep_robust_eeg_0.4",
    ("EEGNet", "MEG 40 %"): "deep_robust_meg_0.4"}

COLOR = {"EEG": "#E69F00", "MEG": "#0072B2", "Early fusion": "#009E73", "Late fusion": "#555555",
         "Switch: confidence": "#999999", "Switch: subject-level": "#999999", GATE: "#CC79A7"}
MARKER = {"EEG": "o", "MEG": "s", "Early fusion": "^", "Late fusion": "v",
          "Switch: confidence": "D", "Switch: subject-level": "P", GATE: "*"}
LINESTYLE = {"EEG": ":", "MEG": ":", "Early fusion": "--", "Late fusion": "-.", GATE: "-"}
NAME = {"EEG": "EEG", "MEG": "MEG", "Early fusion": "Early fusion", "Late fusion": "Late fusion",
        "Switch: confidence": "Confidence switch", "Switch: subject-level": "Subject-level switch", GATE: "NeuroSwitch"}
TICK3 = {"EEG": "EEG", "MEG": "MEG", "Early fusion": "Early\nfusion", "Late fusion": "Late\nfusion",
         "Switch: confidence": "Confidence\nswitch", "Switch: subject-level": "Subject-\nlevel switch", GATE: "NeuroSwitch"}
TITLE = {"LDA": "Linear discriminant analysis experts", "EEGNet": "EEGNet experts"}

plt.rcParams.update({
    "font.size": 10, "axes.titlesize": 10, "axes.labelsize": 10, "legend.fontsize": 9,
    "xtick.labelsize": 8, "ytick.labelsize": 8, "axes.spines.top": False, "axes.spines.right": False,
    "xtick.direction": "out", "ytick.direction": "out", "legend.frameon": False,
    "axes.titlelocation": "left", "pdf.fonttype": 42, "ps.fonttype": 42,
    "savefig.bbox": "tight", "savefig.dpi": 400, "hatch.linewidth": 0.6})


def load(folder):
    return {s: json.load(open(RAW / folder / "faces_vs_scrambled" / f"sub-{s:02d}.json")) for s in SUBJECTS}


DATA = {key: load(folder) for key, folder in CONDITIONS.items()}


def ba(key, method):
    """Balanced accuracy (%) of one method for the 16 participants."""
    return np.array([100 * DATA[key][s]["metrics"][method]["balanced_accuracy"] for s in SUBJECTS])


def share(key, expert):
    return np.array([100 * DATA[key][s]["gate_learned_share"][expert] for s in SUBJECTS])


def holm(p):
    p = np.asarray(p, float)
    adjusted, running = np.empty_like(p), 0.0
    for rank, i in enumerate(np.argsort(p)):
        running = max(running, min(1.0, (len(p) - rank) * p[i]))
        adjusted[i] = running
    return adjusted


def fmt_p(p):
    if p < 0.001:
        return "$<$0.001"
    return f"{p:.3f}" if p < 0.05 else f"{p:.2f}"


def best_fixed(key):
    return max(FIXED, key=lambda m: ba(key, m).mean())


def panel_letter(ax, letter, dx, dy):
    ax.text(dx, dy, letter, transform=ax.transAxes, fontsize=11, fontweight="bold", va="bottom", ha="left")


# ---------------- Figure 3: clean data ----------------
fig, axes = plt.subplots(2, 1, figsize=(5.91, 4.2), sharex=True)
x = np.arange(len(METHODS))
for ax, decoder, letter in zip(axes, ["LDA", "EEGNet"], "ab"):
    values = np.column_stack([ba((decoder, "Clean"), m) for m in METHODS])
    for row in values:
        ax.plot(x, row, color="0.75", lw=0.6, zorder=1)
    for i, m in enumerate(METHODS):
        mean = values[:, i].mean()
        ax.plot([i - 0.25, i + 0.25], [mean, mean], color="k", lw=1.4, zorder=3)
        ax.scatter([i], [mean], marker=MARKER[m], s=130 if m == GATE else 60, color=COLOR[m],
                   edgecolor="k", lw=0.6, zorder=4)
    ax.set_ylabel("Balanced accuracy (%)")
    ax.set_title(TITLE[decoder])
    ax.margins(x=0.04, y=0.06)
    panel_letter(ax, letter, -0.11, 1.02)
axes[1].set_xticks(x)
axes[1].set_xticklabels([TICK3[m] for m in METHODS])
fig.tight_layout()
fig.savefig(FIG / "fig3_clean_accuracy.pdf")
plt.close(fig)

# ---------------- Figure 4: robustness ----------------
ORDER = {"LDA": ["MEG 40 %", "MEG 20 %", "Clean", "EEG 20 %", "EEG 40 %"],
         "EEGNet": ["MEG 40 %", "Clean", "EEG 40 %"]}
SHOWN = ["EEG", "MEG", "Early fusion", "Late fusion", GATE]
ticks = lambda conds: [c.replace(" %", "%").replace(" ", "\n") for c in conds]
fig, ax = plt.subplots(2, 2, figsize=(5.78, 4.35), gridspec_kw=dict(width_ratios=[5, 3.4]))
for j, decoder in enumerate(["LDA", "EEGNet"]):
    conds = ORDER[decoder]
    xx = np.arange(len(conds))
    top = ax[0, j]
    for m in SHOWN:
        top.plot(xx, [ba((decoder, c), m).mean() for c in conds], ls=LINESTYLE[m], marker=MARKER[m],
                 color=COLOR[m], ms=10 if m == GATE else 7, mec="k", mew=0.5, lw=1.8 if m == GATE else 1.1,
                 label=NAME[m], zorder=4 if m == GATE else 3)
    top.set_xticks(xx)
    top.set_xticklabels(ticks(conds))
    top.set_title(TITLE[decoder])
    top.margins(x=0.08, y=0.06)
    if j == 0:
        top.set_ylabel("Balanced accuracy (%)")
    bottom = ax[1, j]
    for k, c in enumerate(conds):
        diff = ba((decoder, c), GATE) - ba((decoder, c), best_fixed((decoder, c)))
        jitter = k + np.random.default_rng(k).uniform(-0.18, 0.18, diff.size)
        bottom.scatter(jitter, diff, s=12, color=COLOR[GATE], alpha=0.6, lw=0, zorder=2)
        half = t_dist.ppf(0.975, diff.size - 1) * diff.std(ddof=1) / np.sqrt(diff.size)
        bottom.errorbar(k + 0.32, diff.mean(), yerr=half, fmt="o", color="k", ms=5, capsize=3, lw=1.1, zorder=3)
    bottom.axhline(0, color="0.4", lw=0.8, zorder=1)
    bottom.yaxis.set_major_locator(MaxNLocator(integer=True, nbins=4))
    bottom.set_xticks(xx)
    bottom.set_xticklabels(ticks(conds))
    bottom.set_xlim(-0.5, len(conds) - 0.3)
    bottom.set_title(f"NeuroSwitch minus {best_fixed((decoder, conds[0])).lower()}")
    if j == 0:
        bottom.set_ylabel("Difference (points)")
for a, letter, dx in zip([ax[0, 0], ax[0, 1], ax[1, 0], ax[1, 1]], "abcd", [-0.25, -0.17, -0.25, -0.17]):
    panel_letter(a, letter, dx, 1.08)
fig.supxlabel("Corrupted modality and share of corrupted trials", y=0.085, fontsize=10)
handles, labels = ax[0, 0].get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", ncol=5, bbox_to_anchor=(0.5, 0.0), handlelength=2.4, columnspacing=0.9)
fig.tight_layout(rect=(0, 0.1, 1, 1))
fig.savefig(FIG / "fig4_robustness.pdf")
plt.close(fig)

# ---------------- Figure 5: choices of the gate ----------------
ROWS = {"LDA": ["Clean", "EEG 20 %", "EEG 40 %", "MEG 20 %", "MEG 40 %"], "EEGNet": ["Clean", "EEG 40 %", "MEG 40 %"]}
EXPERTS = [("eeg", "EEG expert", "#E69F00", ""), ("meg", "MEG expert", "#0072B2", "///"),
           ("fused", "Fused expert", "#009E73", "..")]
ROW_LABEL = {"Clean": "Clean", "EEG 20 %": "EEG corrupted, 20%", "EEG 40 %": "EEG corrupted, 40%",
             "MEG 20 %": "MEG corrupted, 20%", "MEG 40 %": "MEG corrupted, 40%"}
fig, ax = plt.subplots(2, 1, figsize=(5.78, 3.2), sharex=True, gridspec_kw=dict(height_ratios=[5, 3]))
for a, decoder, letter in zip(ax, ["LDA", "EEGNet"], "ab"):
    rows = ROWS[decoder]
    y = np.arange(len(rows))[::-1]
    left = np.zeros(len(rows))
    for key, label, color, hatch in EXPERTS:
        v = np.array([share((decoder, c), key).mean() for c in rows])
        a.barh(y, v, left=left, color=color, hatch=hatch, edgecolor="white", lw=0.6, height=0.7, label=label)
        for yi, li, vi in zip(y, left, v):
            if vi >= 8:
                a.text(li + vi / 2, yi, f"{vi:.0f}", ha="center", va="center", fontsize=8,
                       color="black" if key == "eeg" else "white",
                       bbox=dict(boxstyle="round,pad=0.12", fc=color, ec="none") if hatch else None)
        left += v
    a.set_yticks(y)
    a.set_yticklabels([ROW_LABEL[c] for c in rows])
    a.set_xlim(0, 100)
    a.set_title(TITLE[decoder])
    a.tick_params(axis="y", length=0)
    a.spines["left"].set_visible(False)
    panel_letter(a, letter, -0.33, 1.04)
ax[1].set_xlabel("Share of test trials sent to each expert (%)")
handles, labels = ax[0].get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", ncol=3, bbox_to_anchor=(0.55, 0.0))
fig.tight_layout(rect=(0, 0.075, 1, 1))
fig.savefig(FIG / "fig5_gate_choices.pdf")
plt.close(fig)

# ---------------- Table 2: balanced accuracy ----------------
cols = list(CONDITIONS)
lines = [r"\begin{tabular}{l*{5}{c}*{3}{c}}", r"\toprule",
         r" & \multicolumn{5}{c}{Linear discriminant analysis} & \multicolumn{3}{c}{EEGNet} \\",
         r"\cmidrule(lr){2-6}\cmidrule(lr){7-9}",
         r"Method & Clean & EEG 20\,\% & EEG 40\,\% & MEG 20\,\% & MEG 40\,\% & Clean & EEG 40\,\% & MEG 40\,\% \\",
         r"\midrule"]
best = {key: round(max(ba(key, m).mean() for m in METHODS), 1) for key in cols}
for m in METHODS:
    cells = []
    for key in cols:
        v = ba(key, m)
        cell = f"{v.mean():.1f} ({v.std(ddof=1):.1f})"
        cells.append(r"\textbf{" + cell + "}" if round(v.mean(), 1) == best[key] else cell)
    lines.append(NAME[m] + " & " + " & ".join(cells) + r" \\")
    if m == "Late fusion":
        lines.append(r"\addlinespace")
lines += [r"\bottomrule", r"\end{tabular}"]
(TAB / "table2_balanced_accuracy.tex").write_text("\n".join(lines) + "\n")

# ---------------- Table 3: NeuroSwitch against each fixed strategy ----------------
lines = [r"\begin{tabular}{ll*{4}{c}}", r"\toprule",
         r"Experts & Condition & vs EEG & vs MEG & vs early fusion & vs late fusion \\", r"\midrule"]
for key in cols:
    decoder, cond = key
    diffs = {b: ba(key, GATE) - ba(key, b) for b in FIXED}
    p = holm([wilcoxon(diffs[b]).pvalue for b in FIXED])
    cells = [f"{diffs[b].mean():+.1f} ({int((diffs[b] > 0).sum())}; {fmt_p(p[k])})".replace("-", "$-$")
             for k, b in enumerate(FIXED)]
    label = ("Linear discriminant analysis" if decoder == "LDA" else "EEGNet") if cond == "Clean" else ""
    lines.append(f"{label} & {cond.replace(' %', chr(92) + ',' + chr(92) + '%')} & " + " & ".join(cells) + r" \\")
    if key == ("LDA", "MEG 40 %"):
        lines.append(r"\midrule")
lines += [r"\bottomrule", r"\end{tabular}"]
(TAB / "table3_neuroswitch_vs_fixed.tex").write_text("\n".join(lines) + "\n")
print("written:", FIG, TAB)
