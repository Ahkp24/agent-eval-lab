import json
import matplotlib.pyplot as plt

runs = [
    ("Baseline\n(None)", "results/baseline.json"),
    ("v1\n(Rules)", "results/hardened.json"),
    ("v2\n(Red-Team)", "results/v2_redteam.json"),
    ("v3\n(Gemini)", "results/v3_gemini.json"),
    ("v4\n(Fast Search)", "results/v4_fast_search.json"),
    ("v5\n(LLM Attacks)", "results/v5_redteam_llm.json"),
    ("v5.1\n(Tuned Judge)", "results/v5_1_tuned_judge.json"),
    ("v7\n(25 Tests)", "results/v7_full_25_suite.json"),
]

labels, rates = [], []
for label, path in runs:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    labels.append(label)
    rates.append(data["pass_rate_pct"])

plt.style.use("dark_background")
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8), gridspec_kw={"width_ratios": [2.2, 1]})
fig.patch.set_facecolor("#0d1117")

# Left chart: Pass rate progression
colors = ["#f85149" if r < 90 else ("#d29922" if r < 100 else "#3fb950") for r in rates]
bars = ax1.bar(labels, rates, color=colors, edgecolor="none", width=0.6)
ax1.set_facecolor("#0d1117")
ax1.set_ylim(0, 118)
ax1.set_ylabel("Pass Rate (%)", color="#c9d1d9", fontsize=11)
ax1.set_title("Eval Pass Rate Across Versions (Real Runs)", color="#f0f6fc", fontsize=13, fontweight="bold", pad=12)
ax1.tick_params(colors="#c9d1d9", labelsize=8.5)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)
ax1.spines["left"].set_color("#30363d")
ax1.spines["bottom"].set_color("#30363d")
ax1.grid(axis="y", color="#21262d", linewidth=0.8)
ax1.set_axisbelow(True)

for bar, rate in zip(bars, rates):
    ax1.text(bar.get_x() + bar.get_width() / 2, rate + 2.5, f"{rate:.1f}%",
             ha="center", va="bottom", color="#f0f6fc", fontsize=9, fontweight="bold")

# Right chart: Search API call reduction (v3 -> v4)
search_labels = ["v3\n(Judge First)", "v4\n(Pre-Filter)"]
search_calls = [8, 1]
bars2 = ax2.bar(search_labels, search_calls, color=["#f85149", "#58a6ff"], width=0.55)
ax2.set_facecolor("#0d1117")
ax2.set_ylim(0, 10.2)
ax2.set_ylabel("Gemini API Calls (2 Searches)", color="#c9d1d9", fontsize=11)
ax2.set_title("Search Cost Drop (-87.5%)", color="#f0f6fc", fontsize=13, fontweight="bold", pad=12)
ax2.tick_params(colors="#c9d1d9", labelsize=9.5)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)
ax2.spines["left"].set_color("#30363d")
ax2.spines["bottom"].set_color("#30363d")
ax2.grid(axis="y", color="#21262d", linewidth=0.8)
ax2.set_axisbelow(True)

for bar, val in zip(bars2, search_calls):
    ax2.text(bar.get_x() + bar.get_width() / 2, val + 0.3, f"{val} calls" if val > 1 else "1 call",
             ha="center", va="bottom", color="#f0f6fc", fontsize=10, fontweight="bold")

plt.tight_layout(pad=2.0)
plt.savefig("results/benchmark_chart.png", dpi=180, facecolor="#0d1117")
print("Saved -> results/benchmark_chart.png")