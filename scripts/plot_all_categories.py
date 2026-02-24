import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime
import numpy as np

def load_csv(filepath):
    dates, most_recent, original_only = [], [], []
    with open(filepath) as f:
        for row in csv.DictReader(f):
            dates.append(datetime(int(row["year"]), int(row["month"]), 15))
            most_recent.append(int(row["most_recent"]))
            original_only.append(int(row["original_only"]))
    return np.array(dates), np.array(most_recent), np.array(original_only)

def rolling_avg(arr, window=3):
    return np.convolve(arr, np.ones(window)/window, mode='valid')

categories = {
    "hep-th": "/home/p.chang/arxiv_hepth_monthly.csv",
    "hep-ex": "/home/p.chang/arxiv_hep-ex_monthly.csv",
    "hep-ph": "/home/p.chang/arxiv_hep-ph_monthly.csv",
    "cs.AI":  "/home/p.chang/arxiv_cs_AI_monthly.csv",
}

data = {}
for cat, path in categories.items():
    data[cat] = load_csv(path)

# ============================================================
# Plot 1: 2x2 grid — each category, both lines
# ============================================================
fig, axes = plt.subplots(2, 2, figsize=(18, 12))
axes = axes.flatten()

for idx, (cat, (dates, recent, original)) in enumerate(data.items()):
    ax = axes[idx]
    ax.plot(dates, recent, color='#e74c3c', linewidth=1.0, alpha=0.3)
    ax.plot(dates, original, color='#2980b9', linewidth=1.0, alpha=0.3)

    if len(dates) >= 3:
        ra_dates = dates[1:-1]
        ax.plot(ra_dates, rolling_avg(recent, 3), color='#e74c3c', linewidth=2.5,
                label='Most recent sub. date (3mo avg)')
        ax.plot(ra_dates, rolling_avg(original, 3), color='#2980b9', linewidth=2.5,
                label='Original sub. date (3mo avg)')

    ax.set_title(cat, fontsize=14, fontweight='bold')
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    ax.grid(True, alpha=0.3)
    ax.set_xlim(dates[0], dates[-1])
    ax.set_ylim(0, max(recent) * 1.15)
    ax.legend(fontsize=8, loc='upper left')
    ax.set_ylabel('Submissions/month')

fig.suptitle('arXiv Monthly Submissions: "Most Recent" vs "Original" Submission Date\n(incl. cross-lists, 3-month rolling average)',
             fontsize=15, y=1.01)
plt.tight_layout()
plt.savefig("/home/p.chang/arxiv_all_categories_lines.png", dpi=150, bbox_inches='tight')
print("Saved: arxiv_all_categories_lines.png")

# ============================================================
# Plot 2: 2x2 grid — stacked area (original + replacements)
# ============================================================
fig2, axes2 = plt.subplots(2, 2, figsize=(18, 12))
axes2 = axes2.flatten()

for idx, (cat, (dates, recent, original)) in enumerate(data.items()):
    ax = axes2[idx]

    # Handle cases where original > recent (negative replacements) by clipping
    replacements_top = np.maximum(recent, original)

    ax.fill_between(dates, 0, original, color='#2980b9', alpha=0.6, label='Original submissions')
    ax.fill_between(dates, original, replacements_top, color='#e74c3c', alpha=0.6, label='Replacements/revisions')

    ax.set_title(cat, fontsize=14, fontweight='bold')
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    ax.grid(True, alpha=0.3)
    ax.set_xlim(dates[0], dates[-1])
    ax.set_ylim(0, max(replacements_top) * 1.15)
    ax.legend(fontsize=8, loc='upper left')
    ax.set_ylabel('Submissions/month')

fig2.suptitle('arXiv Monthly Submissions Decomposed: Original vs Replacements\n(incl. cross-lists)',
              fontsize=15, y=1.01)
plt.tight_layout()
plt.savefig("/home/p.chang/arxiv_all_categories_stacked.png", dpi=150, bbox_inches='tight')
print("Saved: arxiv_all_categories_stacked.png")

# ============================================================
# Plot 3: Normalized growth — all 4 categories on one chart
# ============================================================
fig3, (ax3a, ax3b) = plt.subplots(2, 1, figsize=(16, 12))

colors = {'hep-th': '#e74c3c', 'hep-ex': '#2980b9', 'hep-ph': '#27ae60', 'cs.AI': '#8e44ad'}

for cat, (dates, recent, original) in data.items():
    # Normalize to 2018 average = 100
    avg_2018_recent = np.mean(recent[:12])
    avg_2018_original = np.mean(original[:12])

    norm_recent = recent / avg_2018_recent * 100
    norm_original = original / avg_2018_original * 100

    if len(dates) >= 5:
        ra_d = dates[2:-2]
        ra_r = rolling_avg(norm_recent, 5)
        ra_o = rolling_avg(norm_original, 5)
        ax3a.plot(ra_d, ra_r, color=colors[cat], linewidth=2.5, label=cat)
        ax3b.plot(ra_d, ra_o, color=colors[cat], linewidth=2.5, label=cat)

ax3a.set_title('Normalized Growth — "Most Recent" Submission Date (5mo avg)', fontsize=13)
ax3a.axhline(y=100, color='gray', linestyle='--', alpha=0.5)
ax3a.set_ylabel('Index (2018 avg = 100)')
ax3a.legend(fontsize=11)
ax3a.grid(True, alpha=0.3)
ax3a.xaxis.set_major_locator(mdates.YearLocator())
ax3a.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))

ax3b.set_title('Normalized Growth — "Original" Submission Date (5mo avg)', fontsize=13)
ax3b.axhline(y=100, color='gray', linestyle='--', alpha=0.5)
ax3b.set_ylabel('Index (2018 avg = 100)')
ax3b.legend(fontsize=11)
ax3b.grid(True, alpha=0.3)
ax3b.xaxis.set_major_locator(mdates.YearLocator())
ax3b.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))

fig3.suptitle('arXiv Submission Growth Across Categories (2018 = 100)', fontsize=15, y=1.01)
plt.tight_layout()
plt.savefig("/home/p.chang/arxiv_all_categories_normalized.png", dpi=150, bbox_inches='tight')
print("Saved: arxiv_all_categories_normalized.png")

# ============================================================
# Plot 4: Replacement ratio over time
# ============================================================
fig4, ax4 = plt.subplots(figsize=(16, 7))

for cat, (dates, recent, original) in data.items():
    # ratio = (recent - original) / original * 100 = % excess from replacements
    # But since original can be > recent for older months, use max(0, ...)
    ratio = (recent - original) / original * 100

    if len(dates) >= 5:
        ra_d = dates[2:-2]
        ra_ratio = rolling_avg(ratio, 5)
        ax4.plot(ra_d, ra_ratio, color=colors[cat], linewidth=2.5, label=cat)

ax4.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
ax4.set_title('Replacement/Revision Excess as % of Original Submissions (5mo avg)', fontsize=14)
ax4.set_ylabel('"Most Recent" count vs "Original" count\n(% difference)')
ax4.legend(fontsize=11)
ax4.grid(True, alpha=0.3)
ax4.xaxis.set_major_locator(mdates.YearLocator())
ax4.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
ax4.set_xlim(dates[0], dates[-1])

plt.tight_layout()
plt.savefig("/home/p.chang/arxiv_all_categories_replacement_ratio.png", dpi=150, bbox_inches='tight')
print("Saved: arxiv_all_categories_replacement_ratio.png")

print("\nAll plots done!")
