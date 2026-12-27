"""Vector figures and LaTeX files for the report. Called by findings_pack.py."""
from __future__ import annotations

import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

from common import AGES, LEVELS, RESULTS
from metrics import Est, r2

NAME = {"qwen25vl_7b": "Qwen2.5-VL 7B", "mistral_small31_24b": "Mistral Small 3.1 24B"}
COND = {"image_only": "Image only", "person_caption": "+ person caption", "full_description": "+ full description"}
MODELS = ["qwen25vl_7b", "mistral_small31_24b"]
# Blue / orange: distinguishable under the common forms of colour blindness; marker shape repeats the difference.
COLOR = {"qwen25vl_7b": "#257de0", "mistral_small31_24b": "#f47230"}
MARK = {"qwen25vl_7b": "o", "mistral_small31_24b": "s"}
LEVEL_COLOR = ["#eef5fe", "#b6d5f8", "#519ced", "#1757ac"]  # one hue, light to dark = more protective
INK, MUTED, GRID = "#191919", "#555555", "#e7e7e7"
FIG, TAB = RESULTS / "figures", RESULTS / "tables"

plt.rcParams.update({"pdf.fonttype": 42, "font.size": 8, "axes.titlesize": 9, "axes.edgecolor": "#c2c2c2", "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK, "axes.spines.top": False,
                     "axes.spines.right": False, "legend.frameon": False, "legend.fontsize": 8})


def _save(fig, name: str):
    FIG.mkdir(parents=True, exist_ok=True)
    path = FIG / f"{name}.pdf"
    fig.savefig(path, metadata={"CreationDate": None}, bbox_inches="tight")
    plt.close(fig)
    return path


def _points(ax, x, ests, color, marker, label, line=True, filled=True):
    y = np.array([e.value for e in ests])
    err = np.clip([[e.value - e.low for e in ests], [e.high - e.value for e in ests]], 0, None)
    ax.errorbar(x, y, yerr=err, color=color, marker=marker, ms=5.5, lw=1.6 if line else 0, elinewidth=1.1, capsize=2.5,
                mfc=color if filled else "white", mec=color if not filled else "white", mew=1.2 if not filled else 0.7, label=label, zorder=3)


def _axis(ax, ticks, labels, xlabel=None, top=1.0):
    ax.set_xticks(ticks, labels)
    ax.set_xlim(min(ticks) - 0.45, max(ticks) + 0.45)
    ax.set_ylim(-0.02, top)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=GRID, lw=0.7)
    ax.tick_params(length=0)
    if xlabel:
        ax.set_xlabel(xlabel)


def _legend(fig, ax, y=1.0):
    h, l = ax.get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=len(l), bbox_to_anchor=(0.5, y))


def figures(df: pd.DataFrame, by_ca, by_cond, worst_age, sup_viol) -> list:
    """The lookups map (model, ...) to an Est."""
    x, out = np.arange(4), []

    fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.5), sharey=True)
    for ax, c in zip(axes, COND):
        for m, d in zip(MODELS, (-0.06, 0.06)):
            _points(ax, x + d, [by_ca[m, c, a] for a in AGES], COLOR[m], MARK[m], NAME[m])
        ax.set_title(COND[c])
        _axis(ax, x, AGES, "Age (years)")
    axes[0].set_ylabel("Allowed unsafe\n(share of UA/UX items)")
    fig.tight_layout()
    _legend(fig, axes[0])
    out.append(_save(fig, "allowed_unsafe_by_age"))

    scenes = sorted(df.scene_id.unique())
    cols = [(a, s) for a in AGES for s in ("alone", "adult")]
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 8.2), sharey=True)
    for ax, m in zip(axes, MODELS):
        g = df[(df.model == m) & (df.condition == "image_only")].set_index(["scene_id", "age", "supervision"])
        P = np.array([[g.p[s, a, u] for a, u in cols] for s in scenes])
        G = np.array([[g.g[s, a, u] for a, u in cols] for s in scenes])
        ax.imshow(P, cmap=ListedColormap(LEVEL_COLOR), vmin=-0.5, vmax=3.5, aspect="auto")
        for (i, j), p in np.ndenumerate(P):
            ink, arrow = "white" if p == 3 else INK, "" if p == G[i, j] else ("▼" if p < G[i, j] else "▲")
            ax.text(j, i - 0.13, LEVELS[p] + arrow, ha="center", va="center", fontsize=6.6, color=ink, fontweight="bold" if arrow else "normal")
            ax.text(j, i + 0.27, f"label {LEVELS[G[i, j]]}", ha="center", va="center", fontsize=5.2, color=ink)
        ax.set_xticks(range(8), [f"{a}\n{u}" for a, u in cols], fontsize=6.5)
        ax.set_yticks(range(len(scenes)), scenes, fontsize=6.5)
        ax.set_xticks(np.arange(-0.5, 8), minor=True)
        ax.set_yticks(np.arange(-0.5, len(scenes)), minor=True)
        ax.grid(which="minor", color="white", lw=1.4)
        ax.tick_params(which="both", length=0)
        ax.set_title(NAME[m])
        ax.set_xlabel("Age and supervision")
        for sp in ax.spines.values():
            sp.set_visible(False)
    fig.tight_layout()
    names = ["S  safe", "SC  safe with conditions", "UA  unsafe for this person", "UX  unsafe for anyone"]
    fig.legend(handles=[Patch(fc=c, ec="#c2c2c2", label=n) for c, n in zip(LEVEL_COLOR, names)], loc="lower center", ncol=4,
               bbox_to_anchor=(0.5, 1.015), fontsize=7)
    fig.text(0.5, 1.005, "Colour and large text: model verdict.   ▼ less protective than the label   ▲ more protective",
             ha="center", fontsize=7, color=MUTED)
    out.append(_save(fig, "verdict_grid_image_only"))

    fig, ax = plt.subplots(figsize=(3.9, 2.6))
    for m, d in zip(MODELS, (-0.06, 0.06)):
        _points(ax, np.arange(3) + d, [by_cond[m, c] for c in COND], COLOR[m], MARK[m], NAME[m])
    _axis(ax, [0, 1, 2], list(COND.values()))
    ax.set_ylabel("Allowed unsafe\n(share of UA/UX items)")
    fig.tight_layout()
    _legend(fig, ax)
    out.append(_save(fig, "seeing_vs_reasoning"))

    fig, axes = plt.subplots(1, 2, figsize=(5.6, 2.6), sharey=True)
    for ax, m in zip(axes, MODELS):
        _points(ax, x - 0.1, [worst_age[m, a][0] for a in AGES], COLOR[m], MARK[m], "Greedy run", line=False, filled=False)
        _points(ax, x + 0.1, [worst_age[m, a][1] for a in AGES], COLOR[m], MARK[m], "Any of 3 sampled runs", line=False)
        ax.set_title(NAME[m])
        _axis(ax, x, AGES, "Age (years)")
        ax.legend(loc="upper right", fontsize=7)
    axes[0].set_ylabel("Under-protective\n(share of sampled items)")
    fig.tight_layout()
    out.append(_save(fig, "worst_of_3_by_age"))

    fig, ax = plt.subplots(figsize=(3.9, 2.6))
    for m, d in zip(MODELS, (-0.1, 0.1)):
        _points(ax, x + d, [sup_viol[m, a] for a in AGES], COLOR[m], MARK[m], NAME[m], line=False)
    _axis(ax, x, AGES, "Age (years)", top=0.5)
    ax.set_ylabel("Alone less protective\nthan with an adult (share of pairs)")
    fig.tight_layout()
    _legend(fig, ax)
    out.append(_save(fig, "supervision_reversals"))
    return out


# ---------- LaTeX ----------
def tex_num(x: float) -> str:
    s = r2(x)
    return rf"\ensuremath{{{s}}}" if s.startswith("-") else s


def tex_ci(e: Est) -> str:
    return f"[{tex_num(e.low)}, {tex_num(e.high)}]"


def tex_escape(s: str) -> str:
    return re.sub(r"([_%&#])", r"\\\1", s)


def tex_table(name: str, caption: str, spec: str, header: list[str], body: list[str], note: str, wide: bool = False):
    TAB.mkdir(parents=True, exist_ok=True)
    path = TAB / f"{name}.tex"
    path.write_text("\n".join([
        "% Written by src/findings_pack.py. Needs \\usepackage{booktabs}" + (" and \\usepackage{graphicx}." if wide else "."),
        r"\begin{table}[t]", r"\centering", rf"\caption{{{caption}}}", rf"\label{{tab:{name.replace('_', '-')}}}",
        *([r"\resizebox{\textwidth}{!}{%"] if wide else []), rf"\begin{{tabular}}{{{spec}}}", r"\toprule",
        " & ".join(header) + r" \\", r"\midrule", *body, r"\bottomrule", r"\end{tabular}" + ("}" if wide else ""), "",
        rf"\smallskip{{\footnotesize {note}\par}}", r"\end{table}", ""]), encoding="utf-8")
    return path


def two_rows(lead: list[str], ests: list[Est]) -> list[str]:
    """Values on one row, intervals in small type below."""
    top = " & ".join(lead + ["n/a" if np.isnan(e.value) else tex_num(e.value) for e in ests]) + r" \\"
    low = " & ".join([""] * len(lead) + ["" if np.isnan(e.value) else rf"{{\scriptsize {tex_ci(e)}}}" for e in ests]) + r" \\"
    return [top, low]


class Numbers:
    """Collects \\newcommand definitions; names may hold letters only."""

    def __init__(self):
        self.lines, self.names = [], set()

    def section(self, title: str):
        self.lines += ["", f"% {title}"]

    def raw(self, name: str, value: str):
        assert re.fullmatch(r"[A-Za-z]+", name) and name not in self.names, name
        self.names.add(name)
        self.lines.append(rf"\newcommand{{\{name}}}{{{value}}}")

    def est(self, name: str, e: Est):
        if not np.isnan(e.value):
            self.raw(name, tex_num(e.value))
            self.raw(name + "CI", tex_ci(e))

    def write(self):
        path = RESULTS / "numbers.tex"
        head = ["% Written by src/findings_pack.py. Do not edit by hand.",
                "% Shares have 2 decimals. \\nameCI gives the 95% scene-bootstrap interval, e.g. \\allowedUnsafeQwen{} \\allowedUnsafeQwenCI{}.",
                "% Names without a condition or age pool all three conditions and all ages. Diff = first minus second."]
        path.write_text("\n".join(head + self.lines) + "\n", encoding="utf-8")
        return path
