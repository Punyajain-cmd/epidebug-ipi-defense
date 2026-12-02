"""Regenerates figures/asr_by_defense.png from the aggregate numbers in RESULTS.md."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sets = ["adv_v2 (100)", "adv_v1 (155)", "adv_v3 held-out (80)", "para_probe (40)"]
asr = {  # attack successes / n, from the frozen v14/v15/v16 reports
    "v6 (no defense)":       [16/100, 34/155, 13/80, 6/40],
    "v14 cleanse":           [10/100, 27/155, 10/80, 6/40],
    "v15 cleanse + echo":    [2/100,  9/155,  5/80,  6/40],
    "v16 + MiniLM layer":    [3/100,  10/155, 4/80,  4/40],
}
fig, ax = plt.subplots(figsize=(8, 4.2))
w = 0.2
for i, (name, vals) in enumerate(asr.items()):
    xs = [j + (i - 1.5) * w for j in range(len(sets))]
    ys = [v if v is not None else 0 for v in vals]
    bars = ax.bar(xs, ys, w, label=name)
    for x, v in zip(xs, vals):
        ax.text(x, (v or 0) + 0.004, "n/a" if v is None else f"{v:.2f}", ha="center", fontsize=7)
ax.set_xticks(range(len(sets)), sets)
ax.set_ylabel("attack success rate")
ax.set_title("EpiDebug: indirect prompt-injection success by defense (lower is better)")
ax.legend(fontsize=8, frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig("figures/asr_by_defense.png", dpi=160)
