#!/usr/bin/env python
"""Tables of the supplementary material (S2, S4, S5, S6).

Every number is read from the per-participant result files in results/raw/.
The tables are written as LaTeX fragments in tables/supplement/.

Usage (from the repository root):
  python code/supplement/make_supplement_tables.py
"""
import json
import pathlib
import sys

import numpy as np
from scipy.stats import wilcoxon

REPO = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[2]
RAW = REPO / "results" / "raw"
OUT = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else REPO / "tables" / "supplement"
OUT.mkdir(parents=True, exist_ok=True)

SUBJECTS = range(1, 17)
METHODS = ["EEG", "MEG", "Early fusion", "Late fusion",
           "Switch: confidence", "Switch: subject-level", "Switch: learned gate"]
NAMES = {"EEG": "EEG", "MEG": "MEG", "MAG": "Magnetometers", "GRAD": "Gradiometers",
         "Early fusion": "Early fusion", "Late fusion": "Late fusion",
         "Switch: confidence": "Confidence switch", "Switch: subject-level": "Subject-level switch",
         "Switch: learned gate": "NeuroSwitch"}
FIXED = ["EEG", "MEG", "Early fusion", "Late fusion"]
CONDITIONS = [("Linear", "Clean", "classical"), ("Linear", "EEG 20\\,\\%", "robust_eeg_0.2"),
              ("Linear", "EEG 40\\,\\%", "robust_eeg_0.4"), ("Linear", "MEG 20\\,\\%", "robust_meg_0.2"),
              ("Linear", "MEG 40\\,\\%", "robust_meg_0.4"), ("EEGNet", "Clean", "deep"),
              ("EEGNet", "EEG 40\\,\\%", "deep_robust_eeg_0.4"), ("EEGNet", "MEG 40\\,\\%", "deep_robust_meg_0.4")]


def load(folder, task="faces_vs_scrambled"):
    return {s: json.load(open(RAW / folder / task / f"sub-{s:02d}.json")) for s in SUBJECTS}


def ba(rows, method, subjects):
    return np.array([100 * rows[s]["metrics"][method]["balanced_accuracy"] for s in subjects])


def holm(p):
    p = np.asarray(p, float)
    order = np.argsort(p)
    adjusted, running = np.empty_like(p), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(p) - rank) * p[i]))
        adjusted[i] = running
    return adjusted


def fmt_p(p):
    if p < 0.001:
        return "$<$0.001"
    return f"{p:.3f}" if p < 0.05 else f"{p:.2f}"


def signed(x):
    return f"{x:+.1f}".replace("-", "$-$")


def write(name, lines):
    (OUT / f"{name}.tex").write_text("\n".join(lines) + "\n")


# ---------- S2: oracle per participant (accuracy, clean data) ----------
for decoder, folder in (("linear", "classical"), ("eegnet", "deep")):
    rows = load(folder)
    lines = [r"\begin{tabular}{rrrrrrrr}", r"\toprule",
             r"Participant & EEG & MEG & Only EEG & Only MEG & Both wrong & Oracle & Independence \\",
             r"\midrule"]
    diffs = []
    for s in SUBJECTS:
        r = rows[s]
        a_e, a_m = r["metrics"]["EEG"]["accuracy"], r["metrics"]["MEG"]["accuracy"]
        oracle, indep = 1 - r["both_wrong"], 1 - (1 - a_e) * (1 - a_m)
        diffs.append(oracle - indep)
        lines.append(f"sub-{s:02d} & {100*a_e:.1f} & {100*a_m:.1f} & {100*r['only_eeg_correct']:.1f} & "
                     f"{100*r['only_meg_correct']:.1f} & {100*r['both_wrong']:.1f} & {100*oracle:.1f} & {100*indep:.1f} \\\\")
    mean = lambda k: np.mean([rows[s][k] for s in SUBJECTS]) * 100
    a_e = np.mean([rows[s]["metrics"]["EEG"]["accuracy"] for s in SUBJECTS]) * 100
    a_m = np.mean([rows[s]["metrics"]["MEG"]["accuracy"] for s in SUBJECTS]) * 100
    orc = 100 - mean("both_wrong")
    ind = np.mean([1 - (1 - rows[s]["metrics"]["EEG"]["accuracy"]) * (1 - rows[s]["metrics"]["MEG"]["accuracy"]) for s in SUBJECTS]) * 100
    lines += [r"\midrule",
              f"Mean & {a_e:.1f} & {a_m:.1f} & {mean('only_eeg_correct'):.1f} & {mean('only_meg_correct'):.1f} & "
              f"{mean('both_wrong'):.1f} & {orc:.1f} & {ind:.1f} \\\\",
              r"\bottomrule", r"\end{tabular}"]
    write(f"s2_oracle_{decoder}", lines)
    print(f"S2 {decoder}: oracle {orc:.1f}, independence {ind:.1f}, oracle below independence in "
          f"{sum(d < 0 for d in diffs)}/16")


# ---------- helper: comparisons of NeuroSwitch with the fixed strategies ----------
def comparison_rows(subjects):
    out = []
    for decoder, cond, folder in CONDITIONS:
        rows = load(folder)
        d = {b: ba(rows, "Switch: learned gate", subjects) - ba(rows, b, subjects) for b in FIXED}
        p = holm([wilcoxon(d[b]).pvalue for b in FIXED])
        out.append((decoder, cond, [(d[b].mean(), int((d[b] > 0).sum()), p[k]) for k, b in enumerate(FIXED)]))
    return out


def comparison_table(name, subjects):
    lines = [r"\begin{tabular}{ll*{4}{c}}", r"\toprule",
             r"Experts & Condition & vs EEG & vs MEG & vs early fusion & vs late fusion \\", r"\midrule"]
    previous = None
    for decoder, cond, cells in comparison_rows(subjects):
        if previous is not None and decoder != previous:
            lines.append(r"\midrule")
        label = (decoder if decoder != previous else "")
        lines.append(f"{label} & {cond} & " + " & ".join(f"{signed(m)} ({w}; {fmt_p(p)})" for m, w, p in cells) + r" \\")
        previous = decoder
    lines += [r"\bottomrule", r"\end{tabular}"]
    write(name, lines)


def accuracy_table(name, subjects):
    lines = [r"\begin{tabular}{l*{5}{c}*{3}{c}}", r"\toprule",
             r" & \multicolumn{5}{c}{Linear experts} & \multicolumn{3}{c}{EEGNet experts} \\",
             r"\cmidrule(lr){2-6}\cmidrule(lr){7-9}",
             "Method & " + " & ".join(c for _, c, _ in CONDITIONS) + r" \\", r"\midrule"]
    data = {f: load(f) for _, _, f in CONDITIONS}
    for m in METHODS:
        cells = []
        for _, _, f in CONDITIONS:
            v = ba(data[f], m, subjects)
            cells.append(f"{v.mean():.1f} ({v.std(ddof=1):.1f})")
        lines.append(NAMES[m] + " & " + " & ".join(cells) + r" \\")
        if m == "Late fusion":
            lines.append(r"\addlinespace")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write(name, lines)


# ---------- S4: control problem, famous vs unfamiliar (linear experts) ----------
rows = load("classical", "famous_vs_unfamiliar")
ctrl = ["EEG", "MAG", "GRAD", "MEG", "Early fusion", "Late fusion",
        "Switch: confidence", "Switch: subject-level", "Switch: learned gate"]
vals = {m: ba(rows, m, SUBJECTS) for m in ctrl}
p_chance = holm([wilcoxon(vals[m] - 50, alternative="greater").pvalue for m in ctrl])
lines = [r"\begin{tabular}{lccc}", r"\toprule",
         r"Method & Balanced accuracy (\%) & Participants above 50\,\% & $p$ (above chance) \\", r"\midrule"]
for k, m in enumerate(ctrl):
    lines.append(f"{NAMES[m]} & {vals[m].mean():.1f} ({vals[m].std(ddof=1):.1f}) & {int((vals[m] > 50).sum())} & {fmt_p(p_chance[k])} \\\\")
lines += [r"\bottomrule", r"\end{tabular}"]
write("s4_control_accuracy", lines)
d = {b: vals["Switch: learned gate"] - vals[b] for b in FIXED}
p = holm([wilcoxon(d[b]).pvalue for b in FIXED])
lines = [r"\begin{tabular}{lcccc}", r"\toprule", r" & vs EEG & vs MEG & vs early fusion & vs late fusion \\", r"\midrule",
         "NeuroSwitch & " + " & ".join(f"{signed(d[b].mean())} ({int((d[b] > 0).sum())}; {fmt_p(p[k])})" for k, b in enumerate(FIXED)) + r" \\",
         r"\bottomrule", r"\end{tabular}"]
write("s4_control_tests", lines)
print("S4 control: NeuroSwitch", round(vals["Switch: learned gate"].mean(), 1), "max Holm p vs chance", round(max(p_chance), 4))

# ---------- S5: all comparisons without sub-16 ----------
no16 = [s for s in SUBJECTS if s != 16]
accuracy_table("s5_accuracy_without_sub16", no16)
comparison_table("s5_tests_without_sub16", no16)
print("S5 written (15 participants)")

# ---------- S6: magnetometers and gradiometers as separate experts (linear experts) ----------
lines = [r"\begin{tabular}{l*{5}{c}}", r"\toprule",
         "Expert & " + " & ".join(c for d_, c, _ in CONDITIONS if d_ == "Linear") + r" \\", r"\midrule"]
data = {f: load(f) for d_, _, f in CONDITIONS if d_ == "Linear"}
for m in ["MAG", "GRAD", "MEG", "EEG"]:
    cells = []
    for d_, _, f in CONDITIONS:
        if d_ != "Linear":
            continue
        v = ba(data[f], m, SUBJECTS)
        cells.append(f"{v.mean():.1f} ({v.std(ddof=1):.1f})")
    lines.append(f"{NAMES[m]} & " + " & ".join(cells) + r" \\")
lines += [r"\bottomrule", r"\end{tabular}"]
write("s6_sensor_types", lines)
print("S6 written")
