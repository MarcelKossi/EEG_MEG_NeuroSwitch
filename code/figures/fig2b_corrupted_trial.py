#!/usr/bin/env python
"""Figure 2(b): one trial before and after the corruption of the robustness
experiment.

The trial is synthetic (the preprocessed recordings are not stored in the
repository): a face-like evoked response on six EEG-like channels plus
temporally correlated noise, on the epoch grid of the real data
(-0.2 to 0.8 s, 200 Hz, 201 samples). The corruption is applied with the
pipeline's own function, code/pipeline/common.py::corrupt(), with the settings
of the experiment: gain 5 (x the channel's median within-trial SD), Gaussian
random walk, random spatial weight per channel, 40 % of trials.

Usage (from the repository root):
  python code/figures/fig2b_corrupted_trial.py
Output: figures/fig2b_corrupted_trial.pdf
"""
import pathlib
import sys

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[2]

EEG_COLOR = "#E69F00"
GREY = "#555555"
SIZES = (10, 9, 8)
N_TRIALS, N_SHOWN, SEED = 200, 4, 2026


def style():
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica", "Arial", "TeX Gyre Heros", "Liberation Sans", "DejaVu Sans"],
        "font.size": SIZES[0], "axes.labelsize": SIZES[0], "axes.titlesize": SIZES[0],
        "legend.fontsize": SIZES[1], "xtick.labelsize": SIZES[2], "ytick.labelsize": SIZES[2],
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.titlelocation": "left", "axes.titleweight": "regular",
        "xtick.direction": "out", "ytick.direction": "out",
        "legend.frameon": False, "pdf.fonttype": 42, "ps.fonttype": 42,
        "savefig.dpi": 400, "savefig.bbox": "tight",
    })


def synthetic_trials(seed=SEED):
    """Six EEG-like channels: an evoked response with P1 and N170-like peaks plus AR(1) noise."""
    rng = np.random.default_rng(seed)
    times = np.round(np.linspace(-0.2, 0.8, 201), 4)
    evoked = (1.2 * np.exp(-((times - 0.10) / 0.020) ** 2)
              - 2.5 * np.exp(-((times - 0.17) / 0.025) ** 2)
              + 0.8 * np.exp(-((times - 0.35) / 0.080) ** 2))
    gains = np.array([1.0, 0.8, -0.5, 0.6, 0.9, -0.3])
    noise = np.zeros((N_TRIALS, len(gains), len(times)))
    eps = rng.standard_normal(noise.shape)
    for t in range(1, len(times)):
        noise[:, :, t] = 0.85 * noise[:, :, t - 1] + eps[:, :, t]
    noise /= noise.std(axis=-1, keepdims=True)
    X = (gains[None, :, None] * evoked[None, None, :] + 0.6 * noise).astype(np.float32)
    return X, np.array(["eeg"] * len(gains)), times


def corrupted_example(repo=REPO):
    sys.path.insert(0, str(repo / "code" / "pipeline"))
    import common as C  # the pipeline's corruption function
    X, types, times = synthetic_trials()
    Xc, hit = C.corrupt(X, types, times, target="eeg", rate=0.4, gain=5.0, seed=1)
    i = int(np.flatnonzero(hit[:, 0])[0])
    sd = np.median(X.std(axis=-1), axis=0)          # the channel scale used by corrupt()
    return X[i, :N_SHOWN], Xc[i, :N_SHOWN], times, sd[:N_SHOWN], hit


def make_figure(repo=REPO):
    clean, corrupted, times, sd, hit = corrupted_example(repo)
    gap = 1.15 * np.abs(corrupted).max()
    offsets = gap * np.arange(N_SHOWN)[::-1]
    fig, axes = plt.subplots(1, 2, figsize=(5.9, 2.5), sharey=True, gridspec_kw=dict(wspace=0.08))
    for ax, data, color, title in ((axes[0], clean, EEG_COLOR, "Clean trial"),
                                   (axes[1], corrupted, EEG_COLOR, "Same trial, EEG corrupted")):
        ax.axvline(0, color=GREY, lw=0.6, ls=(0, (3, 2)))
        for k in range(N_SHOWN):
            ax.plot(times, data[k] + offsets[k], color=color, lw=0.9)
        ax.set_title(title)
        ax.set_xlabel("Time after image onset (s)")
        ax.set_xlim(times[0], times[-1])
        ax.set_xticks([0, 0.4, 0.8])
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks(offsets)
    axes[0].set_yticklabels([f"EEG ch. {k + 1}" for k in range(N_SHOWN)])
    axes[0].set_ylim(offsets[-1] - 0.75 * gap, offsets[0] + 0.75 * gap)
    # scale bar: five times the median channel SD, the size of the artifact gain
    bar = 5 * float(np.median(sd))
    x0 = times[-1] - 0.06
    y0 = offsets[-1] - 0.6 * gap
    axes[1].plot([x0, x0], [y0, y0 + bar], color="black", lw=1.4, solid_capstyle="butt")
    axes[1].text(x0 - 0.02, y0 + bar / 2, "5 × channel SD", ha="right", va="center", fontsize=SIZES[1])
    return fig, hit


if __name__ == "__main__":
    style()
    fig, hit = make_figure(REPO)
    print(f"trials corrupted: {int(hit[:, 0].sum())} of {len(hit)}")
    out = REPO / "figures" / "fig2b_corrupted_trial.pdf"
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out)
    print("saved", out)
