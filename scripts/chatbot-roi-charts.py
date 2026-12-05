"""
Generate figures for the chatbot ROI measurement paper.

All numbers come from the TraceProof (ChurnRate) repo:
- Experiment 01 results summarized in docs/research/engine-sota.md
- Offline Czech eval report evals/baseline_cz_offline.json
- Cited papers listed in the MDX captions
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

CANVAS = "#faf9f5"
INK = "#161514"
BODY = "#3a3936"
MUTED = "#6f6d68"
HAIRLINE = "#e2e0db"
PRIMARY = "#7a2e2e"
PRIMARY_SOFT = "#a85a5a"
SUCCESS = "#4f8a5b"
MUTED_BAR = "#8f8c86"

OUT_DIR = (
    Path(__file__).resolve().parents[1]
    / "public"
    / "papers"
    / "chatbot-roi-measurement"
)


def style_axes(ax, grid="y"):
    ax.set_facecolor(CANVAS)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    ax.spines["left"].set_color(HAIRLINE)
    ax.spines["bottom"].set_color(HAIRLINE)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.yaxis.label.set_color(BODY)
    ax.xaxis.label.set_color(BODY)
    ax.title.set_color(INK)
    if grid == "y":
        ax.grid(axis="y", color=HAIRLINE, linewidth=0.8)
    elif grid == "x":
        ax.grid(axis="x", color=HAIRLINE, linewidth=0.8)
    ax.set_axisbelow(True)


def label_bars(ax, bars, fmt, offset):
    for bar in bars:
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + offset,
            fmt(bar.get_height()),
            ha="center",
            va="bottom",
            fontsize=9,
            color=INK,
            fontweight="bold",
        )


def save(fig, name: str):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / name
    fig.savefig(path, dpi=180, bbox_inches="tight", facecolor=CANVAS, pad_inches=0.25)
    plt.close(fig)
    print(f"Wrote {path}")


def figure_1_judge_variants():
    """Experiment 01: precision vs cost per chat for two resolution judges."""
    variants = ["One call,\ntranscript only", "DeepEval\ncompleteness"]
    precision = np.array([61.1, 70.8])
    cost = np.array([0.009, 0.114])
    calls = ["1 call / chat", "10.07 calls / chat"]
    colors = [PRIMARY, MUTED_BAR]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.0, 4.8))
    fig.patch.set_facecolor(CANVAS)

    style_axes(ax1, grid="y")
    bars = ax1.bar(variants, precision, color=colors, width=0.55, edgecolor="none")
    label_bars(ax1, bars, lambda v: f"{v:.1f}%", 1.2)
    ax1.set_ylim(0, 100)
    ax1.set_ylabel("Precision on 'resolved' (%)")
    ax1.set_title("How often 'resolved' was right", fontsize=12, pad=10)

    style_axes(ax2, grid="y")
    bars = ax2.bar(variants, cost, color=colors, width=0.55, edgecolor="none")
    label_bars(ax2, bars, lambda v: f"{v:.3f} Kč", 0.002)
    for bar, text in zip(bars, calls):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() / 2,
            text,
            ha="center",
            va="center",
            fontsize=8.5,
            color=CANVAS,
            fontweight="bold",
        )
    ax2.set_ylim(0, 0.135)
    ax2.set_ylabel("Cost per chat (Kč)")
    ax2.set_title("What each verdict cost", fontsize=12, pad=10)

    fig.suptitle(
        "Experiment 01: two resolution judges on 50 tau-bench retail chats",
        fontsize=13,
        color=INK,
        y=1.03,
    )
    fig.text(
        0.01,
        -0.04,
        "Gemini Flash-Lite, zero reasoning tokens · DeepEval completed 27 of 50 chats · source: TraceProof engine-sota.md",
        fontsize=7.5,
        color=MUTED,
    )

    save(fig, "figure-1-judge-variants.png")


def figure_2_research_evidence():
    """Three published results that shaped the grader design."""
    fig, axes = plt.subplots(1, 3, figsize=(11.0, 4.6))
    fig.patch.set_facecolor(CANVAS)

    panels = [
        (
            "Halo effect\n(median residual r)",
            ["One call,\nall dimensions", "Separate\ncalls"],
            [0.31, 0.16],
            lambda v: f"{v:.2f}",
            0.4,
            "arXiv:2608.29517",
        ),
        (
            "False-fail rate\n(%)",
            ["Uncalibrated\njudge", "30–100 human\nexamples"],
            [56, 10],
            lambda v: f"{v:.0f}%",
            70,
            "arXiv:2608.29517",
        ),
        (
            "Judge accuracy\n(%)",
            ["Monolithic\nfrontier", "Decomposed\nmini-tier"],
            [71.7, 85.8],
            lambda v: f"{v:.1f}%",
            100,
            "arXiv:2604.13717",
        ),
    ]

    for ax, (title, labels, values, fmt, ymax, source) in zip(axes, panels):
        style_axes(ax, grid="y")
        bars = ax.bar(labels, values, color=[MUTED_BAR, PRIMARY], width=0.55, edgecolor="none")
        label_bars(ax, bars, fmt, ymax * 0.015)
        ax.set_ylim(0, ymax)
        ax.set_title(title, fontsize=11, pad=8)
        ax.tick_params(axis="x", labelsize=8.5)
        ax.text(0.5, -0.3, source, transform=ax.transAxes, ha="center", fontsize=7.5, color=MUTED)

    fig.suptitle(
        "Splitting and calibrating the judge beats one big prompt",
        fontsize=13,
        color=INK,
        y=1.04,
    )
    fig.subplots_adjust(wspace=0.35)

    save(fig, "figure-2-research-evidence.png")


def figure_3_pii_recall():
    """PII recall: rules only vs rules plus local Czech NER model."""
    datasets = [
        "ai4privacy CS\n(400 entities)",
        "CNEC 2.0\nperson names (78)",
        "Blind Czech\nSMB chats (112)",
    ]
    rules_only = np.array([40.0, 0.0, 78.6])
    with_ner = np.array([85.5, 87.2, 100.0])

    x = np.arange(len(datasets))
    w = 0.36

    fig, ax = plt.subplots(figsize=(9.4, 5.0))
    fig.patch.set_facecolor(CANVAS)
    style_axes(ax, grid="y")

    b0 = ax.bar(x - w / 2, rules_only, w, color=MUTED_BAR, label="Rules and validators only", edgecolor="none")
    b1 = ax.bar(x + w / 2, with_ner, w, color=PRIMARY, label="Rules plus local Czech NER model", edgecolor="none")
    label_bars(ax, b0, lambda v: f"{v:.1f}%", 1.2)
    label_bars(ax, b1, lambda v: f"{v:.1f}%", 1.2)

    ax.set_xticks(x)
    ax.set_xticklabels(datasets, fontsize=9)
    ax.set_ylabel("Recall (%)")
    ax.set_ylim(0, 115)
    ax.set_title("Czech PII masking recall before anything reaches a model", fontsize=13, pad=12)
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    ax.text(
        0.01,
        -0.2,
        "Cost of the NER model: 6% false positives on 50 name-free CNEC sentences · business facts preserved 98 of 98 · source: evals/baseline_cz_offline.json",
        transform=ax.transAxes,
        fontsize=7.5,
        color=MUTED,
    )

    save(fig, "figure-3-pii-recall.png")


def figure_4_deterministic_checks():
    """Cases checked by the free deterministic stages on blind Czech fixtures."""
    checks = [
        ("Gate: real customer vs junk", 45, 45),
        ("Tool payload parsing", 35, 35),
        ("Tool error detection", 35, 35),
        ("New booking detected", 24, 24),
        ("Human handoff detected", 24, 24),
    ]
    labels = [c[0] for c in checks][::-1]
    correct = np.array([c[1] for c in checks][::-1])
    total = np.array([c[2] for c in checks][::-1])

    fig, ax = plt.subplots(figsize=(9.4, 4.6))
    fig.patch.set_facecolor(CANVAS)
    style_axes(ax, grid="x")

    y = np.arange(len(labels))
    ax.barh(y, total, color=HAIRLINE, height=0.6, edgecolor="none")
    ax.barh(y, correct, color=SUCCESS, height=0.6, edgecolor="none")
    for yi, c, t in zip(y, correct, total):
        ax.text(t + 0.8, yi, f"{c} / {t}", va="center", fontsize=9, color=INK, fontweight="bold")

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9, color=BODY)
    ax.set_xlabel("Test cases classified correctly")
    ax.set_xlim(0, 55)
    ax.set_title("Free rule-based stages on blind Czech test sets", fontsize=13, pad=12)
    ax.text(
        0.01,
        -0.22,
        "Small hand-written fixtures built from the spec only · they show the rules match the spec, not that they generalize",
        transform=ax.transAxes,
        fontsize=7.5,
        color=MUTED,
    )

    save(fig, "figure-4-deterministic-checks.png")


if __name__ == "__main__":
    figure_1_judge_variants()
    figure_2_research_evidence()
    figure_3_pii_recall()
    figure_4_deterministic_checks()
