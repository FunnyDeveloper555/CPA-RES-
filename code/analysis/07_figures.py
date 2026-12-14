"""Fig. 1 (signal flow of CPA-RES (internal tag A2)) and Fig. 2 (operating points on both blind sets).

Reads   results/full_study/blind_seed_means.csv (2022 set, from 02_full_study_2022.py)
        results/part4_2023/blind2023_seed_means.csv (2023 set, from 03_blind_tests_part4.py)
Writes  results/figure_data/fig2_points.csv (the numbers plotted in Fig. 2)
        figures/fig1_signal_flow.png, fig2_operating_points.png
        (6.3 in wide, 600 dpi)
Source  working-notebook cells 74 (points), 80 (Fig. 2), 86 (Fig. 1). In the notebook a style
        helper set the matplotlib parameters and drew the panel letters; the same settings are written out below
        (STYLE and panel_letter) so that this script needs only matplotlib, pandas and numpy. The helper's layout
        checks and crops are left out.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import font_manager as fm
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from matplotlib.transforms import Bbox

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
RES = os.path.join(ROOT, "results")
FIGS = os.path.join(ROOT, "figures")
DATA = os.path.join(RES, "figure_data")
os.makedirs(FIGS, exist_ok=True)
os.makedirs(DATA, exist_ok=True)

# matplotlib settings used for both figures (sizes 9 / 8 / 7 pt for labels / legend / ticks)
STYLE = {
    "font.family": "sans-serif", "font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9, "legend.fontsize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.linewidth": 0.6, "xtick.direction": "out", "ytick.direction": "out",
    "xtick.major.size": 3, "ytick.major.size": 3, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": True, "axes.spines.bottom": True,
    "axes.grid": False, "legend.frameon": False, "figure.dpi": 200, "savefig.dpi": 400, "savefig.bbox": "tight",
    "axes.titleweight": "normal", "axes.titlelocation": "left", "axes.labelweight": "normal", "lines.linewidth": 1.5,
    "patch.linewidth": 0.6, "pdf.fonttype": 42, "ps.fonttype": 42,
}


def panel_letter(ax, letter, dx=-0.18, dy=1.02):
    """Bold panel letter outside the top-left corner of the axes, one point above the base size."""
    ax.text(dx, dy, letter, transform=ax.transAxes, fontweight="bold", fontsize=plt.rcParams["font.size"] + 1, va="bottom", ha="left")


# ---- notebook cell 74 (data part): the points of Fig. 2
s22 = pd.read_csv(os.path.join(RES, "full_study", "blind_seed_means.csv"))
s23 = pd.read_csv(os.path.join(RES, "part4_2023", "blind2023_seed_means.csv")).rename(columns={"stage": "alg"})
MODELS = [("EX", "RES E+X"), ("EXD-padr_nogate-a2b4", "CPA-RES"), ("ED", "RES E+D̂")]
STAGE_NAMES = [("kalman", "Kalman"), ("nslms", "NSLMS"), ("wrls", "wRLS")]
rows = []
for setname, df in [("2022", s22), ("2023", s23)]:
    for alg, aname in STAGE_NAMES:
        for code, mname in MODELS:
            sub = df[(df.alg == alg) & (df.model == code)]
            rows.append(dict(set=setname, stage=aname, model=mname, n=len(sub),
                             st=sub.st_echo.mean(), st_sd=sub.st_echo.std(ddof=1),
                             dt=sub.dt_qual.mean(), dt_sd=sub.dt_qual.std(ddof=1)))
pd.DataFrame(rows).to_csv(os.path.join(DATA, "fig2_points.csv"), index=False)

GREY, BLUE = "#7a7a7a", "#1f5fbf"
INK, EDGE, ARROW, FILL = "#222222", "#8c8c8c", "#7a7a7a", "#e9f0fb"
DH = "D̂"
STAGES = ["Kalman", "NSLMS", "wRLS"]
EX, ED = "RES E+X", "RES E+D̂"


def fig2(path, ylabel, note, xlabel):
    # ---- notebook cell 80
    # Methods: fig2_operating_points.png
    # 1. Inputs: per-seed AECMOS v4 means of each model on the ICASSP 2022 and 2023 blind test sets (800 recordings each).
    # 2. Models: RES E+X, CPA-RES and RES E+D-hat behind the Kalman, NSLMS and wRLS linear stages; six trained seeds per model.
    # 3. Each point is the mean over seeds of the far-end single-talk echo MOS (x) and the double-talk quality MOS (y).
    # 4. Error bars show one standard deviation over the seeds in each direction.
    # 5. The dashed line joins the two baselines of the same stage and test set.
    pts = pd.read_csv(os.path.join(DATA, "fig2_points.csv"), dtype={"set": str})
    fig, axes = plt.subplots(2, 3, figsize=(6.3, 4.3), sharex=True, sharey="row")
    ylims = {"2022": (3.05, 3.75), "2023": (2.50, 3.20)}
    yticks = {"2022": [3.2, 3.4, 3.6], "2023": [2.6, 2.8, 3.0]}
    for r, setname in enumerate(["2022", "2023"]):
        for c, aname in enumerate(STAGES):
            ax = axes[r, c]
            d = pts[(pts["set"] == setname) & (pts["stage"] == aname)].set_index("model")
            ex, ed = d.loc[EX], d.loc[ED]
            ax.plot([ex["st"], ed["st"]], [ex["dt"], ed["dt"]], ls=(0, (3, 2)), lw=0.8, color=GREY, zorder=1)
            for m, mk, face, edge, ms in [(EX, "o", "white", GREY, 5.5), (ED, "s", "white", GREY, 5.2), ("CPA-RES", "o", BLUE, BLUE, 6.5)]:
                p = d.loc[m]
                ax.errorbar(p["st"], p["dt"], xerr=p["st_sd"], yerr=p["dt_sd"], fmt=mk, ms=ms, mfc=face, mec=edge, mew=1.1,
                            ecolor=edge, elinewidth=0.7, capsize=0, zorder=3 if m == "CPA-RES" else 2, label=m)
            ax.set_xlim(3.45, 4.65); ax.set_ylim(*ylims[setname])
            ax.set_xticks([3.6, 4.0, 4.4]); ax.set_yticks(yticks[setname])
            if r == 0:
                ax.set_title(aname, loc="center")
            if c == 0:
                ax.set_ylabel(ylabel(setname))
            panel_letter(ax, "abcdef"[3 * r + c], dx=-0.2 if c == 0 else -0.08)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    order = [labels.index(x) for x in [EX, "CPA-RES", ED]]
    fig.legend([handles[i] for i in order], [labels[i] for i in order], loc="upper center", ncol=3, frameon=False,
               bbox_to_anchor=(0.45, 1.0), handletextpad=0.3, columnspacing=1.6)
    fig.text(0.99, 0.985, note, ha="right", va="top", fontsize=7, color="#555555")
    fig.tight_layout(rect=(0, 0.05, 1, 0.94), w_pad=0.6, h_pad=0.8)
    fig.supxlabel(xlabel, y=0.012, fontsize=plt.rcParams["axes.labelsize"])
    fig.savefig(path, dpi=600)
    plt.close(fig)


def fig1(path, text, lh_t, lh):
    # ---- notebook cell 86
    # Methods: fig1_signal_flow.png
    # 1. Schematic of the CPA-RES processing chain, drawn from the method description in Sections 4 and 5; it shows no data.
    # 2. Boxes: inputs, linear echo canceller, input features (shaded: what differs from a magnitude-input RES),
    #    mask network, output, and the training-only loss and perturbations (dashed).
    W, H = 6.3, 3.3
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")

    def box(x0, y0, x1, y1, title, lines, accent=False, dashed=False, title_size=8, line_size=7):
        ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=0.06",
                                    fc=FILL if accent else "white", ec=BLUE if accent else EDGE, lw=1.2 if accent else 0.8,
                                    ls=(0, (4, 2.5)) if dashed else "-", zorder=1))
        block = (lh_t if title else 0) + len(lines) * lh
        ytop = (y0 + y1) / 2 + block / 2
        if title:
            ax.text((x0 + x1) / 2, ytop - lh_t / 2, title, ha="center", va="center", fontsize=title_size, fontweight="bold", color=INK, zorder=2)
            ytop -= lh_t
        for i, s in enumerate(lines):
            ax.text((x0 + x1) / 2, ytop - lh * (i + 0.5), s, ha="center", va="center", fontsize=line_size, color=INK, zorder=2)

    def arrow(pts, dashed=False):
        for (xa, ya), (xb, yb) in zip(pts[:-2], pts[1:-1]):
            ax.plot([xa, xb], [ya, yb], color=ARROW, lw=0.9, ls=(0, (3, 2)) if dashed else "-", solid_capstyle="butt", zorder=0)
        ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>", mutation_scale=8, color=ARROW, lw=0.9,
                                     ls=(0, (3, 2)) if dashed else "-", shrinkA=0, shrinkB=0, zorder=0))

    box(0.05, 2.80, 1.75, 3.22, text["far"], [])
    box(0.05, 2.28, 1.75, 2.70, text["mic"], [])
    box(2.20, 2.28, 4.55, 3.22, *text["lec"])
    arrow([(1.75, 3.01), (2.20, 3.01)])
    arrow([(1.75, 2.49), (2.20, 2.49)])
    arrow([(3.375, 2.28), (3.375, 2.02), (1.10, 2.02), (1.10, 1.82)])
    ax.text(2.24, 2.055, f"E, {DH}, X → STFT, 20 ms / 10 ms", ha="center", va="bottom", fontsize=7, color=INK)
    box(0.05, 0.92, 2.20, 1.82, *text["feat"], accent=True)
    box(2.45, 0.92, 4.45, 1.82, *text["net"])
    box(4.70, 0.92, 6.25, 1.82, *text["out"])
    arrow([(2.20, 1.37), (2.45, 1.37)])
    arrow([(4.45, 1.37), (4.70, 1.37)])
    box(1.95, 0.05, 4.95, 0.62, *text["train"], dashed=True)
    arrow([(3.45, 0.62), (3.45, 0.92)], dashed=True)
    fig.savefig(path, dpi=600, bbox_inches=Bbox.from_bounds(0, 0, W, H))
    plt.close(fig)


TEXT_EN = {
    "far": "Far-end signal x(n)", "mic": "Microphone signal y(n)",
    "lec": ("Linear echo canceller", ["Kalman, NSLMS or wRLS; 16 taps per bin", f"echo estimate {DH}; output E = Y − {DH}"]),
    "feat": ("Features per bin and frame", [f"log power of E, X and {DH}, normalized", f"coherence E–{DH} and E–X, as 2γ² − 1",
                                            f"E–{DH} cross-phase φ, as cos φ and sin φ", "smoothing α = 0.8; 7 × 161 inputs"]),
    "net": ("Mask network, 1.12 M", ["dense 1127→256, LayerNorm, PReLU", "two GRU layers, 256 units", "dense 256→161, sigmoid → M"]),
    "out": ("Near-end estimate", ["Ŝ = M · E", "keeps the phase of E", "inverse STFT → ŝ(n)"]),
    "train": ("Training only", ["loss weights over-suppression by β = 4", f"level −25 to +5 dB; {DH} gain ±4 dB, delay ≤ 5 ms"]),
}
# English figures (cells 80 and 86)
plt.rcParams.update(STYLE)
fig2(os.path.join(FIGS, "fig2_operating_points.png"), lambda s: f"Double-talk quality\n({s} set)",
     "AECMOS, higher = better on both axes", "Far-end single-talk echo")
fig1(os.path.join(FIGS, "fig1_signal_flow.png"), TEXT_EN, lh_t=0.165, lh=0.135)

print("wrote", sorted(f for f in os.listdir(FIGS) if f.endswith(".png")))
