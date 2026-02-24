import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime
import numpy as np

# Read data
dates = []
most_recent = []
original_only = []

with open("/home/p.chang/arxiv_hepth_monthly.csv", "r") as f:
    reader = csv.DictReader(f)
    for row in reader:
        dates.append(datetime(int(row["year"]), int(row["month"]), 15))
        most_recent.append(int(row["most_recent"]))
        original_only.append(int(row["original_only"]))

dates = np.array(dates)
most_recent = np.array(most_recent)
original_only = np.array(original_only)
replacements = most_recent - original_only

# --- Plot 1: Both lines on same chart ---
fig, ax = plt.subplots(figsize=(16, 8))

ax.plot(dates, most_recent, color='#e74c3c', linewidth=1.5, alpha=0.4, label='_nolegend_')
ax.plot(dates, original_only, color='#2980b9', linewidth=1.5, alpha=0.4, label='_nolegend_')

# 3-month rolling average
def rolling_avg(arr, window=3):
    return np.convolve(arr, np.ones(window)/window, mode='valid')

if len(dates) >= 3:
    ra_dates = dates[1:-1]  # center-aligned for window=3
    ra_recent = rolling_avg(most_recent, 3)
    ra_original = rolling_avg(original_only, 3)

    ax.plot(ra_dates, ra_recent, color='#e74c3c', linewidth=2.5, label='Most recent submission date (3mo avg)')
    ax.plot(ra_dates, ra_original, color='#2980b9', linewidth=2.5, label='Original submission date (3mo avg)')

ax.set_xlabel('Date', fontsize=12)
ax.set_ylabel('Number of submissions', fontsize=12)
ax.set_title('arXiv hep-th Monthly Submissions (incl. cross-lists)\n"Submission date (most recent)" vs "Submission date (original)"', fontsize=14)
ax.legend(fontsize=11, loc='upper left')
ax.xaxis.set_major_locator(mdates.YearLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
ax.xaxis.set_minor_locator(mdates.MonthLocator(bymonth=[4, 7, 10]))
ax.grid(True, alpha=0.3)
ax.set_xlim(dates[0], dates[-1])
ax.set_ylim(0, max(most_recent) * 1.1)

# Annotate the divergence
ax.annotate('Divergence begins\n~mid 2025', xy=(datetime(2025, 7, 1), 832),
            xytext=(datetime(2024, 1, 1), 1050),
            arrowprops=dict(arrowstyle='->', color='gray', lw=1.5),
            fontsize=10, color='gray', ha='center')

plt.tight_layout()
plt.savefig("/home/p.chang/arxiv_hepth_submissions.png", dpi=150)
print("Saved plot 1: arxiv_hepth_submissions.png")

# --- Plot 2: Stacked area showing original vs replacements ---
fig2, ax2 = plt.subplots(figsize=(16, 8))

ax2.fill_between(dates, 0, original_only, color='#2980b9', alpha=0.6, label='Original submissions (new papers)')
ax2.fill_between(dates, original_only, most_recent, color='#e74c3c', alpha=0.6, label='Replacements / revisions')

ax2.set_xlabel('Date', fontsize=12)
ax2.set_ylabel('Number of submissions', fontsize=12)
ax2.set_title('arXiv hep-th Monthly Submissions Decomposed\nOriginal submissions vs. Replacements', fontsize=14)
ax2.legend(fontsize=11, loc='upper left')
ax2.xaxis.set_major_locator(mdates.YearLocator())
ax2.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
ax2.xaxis.set_minor_locator(mdates.MonthLocator(bymonth=[4, 7, 10]))
ax2.grid(True, alpha=0.3)
ax2.set_xlim(dates[0], dates[-1])
ax2.set_ylim(0, max(most_recent) * 1.1)

plt.tight_layout()
plt.savefig("/home/p.chang/arxiv_hepth_stacked.png", dpi=150)
print("Saved plot 2: arxiv_hepth_stacked.png")

# --- Plot 3: Year-over-year comparison by month ---
fig3, (ax3a, ax3b) = plt.subplots(1, 2, figsize=(18, 7))

month_labels = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
colors_year = {'2018': '#bdc3c7', '2019': '#95a5a6', '2020': '#7f8c8d',
               '2021': '#27ae60', '2022': '#2980b9', '2023': '#8e44ad',
               '2024': '#f39c12', '2025': '#e74c3c', '2026': '#c0392b'}

# Read into year-month structure
data_by_year = {}
with open("/home/p.chang/arxiv_hepth_monthly.csv", "r") as f:
    reader = csv.DictReader(f)
    for row in reader:
        yr = row["year"]
        mo = int(row["month"])
        if yr not in data_by_year:
            data_by_year[yr] = {}
        data_by_year[yr][mo] = {
            "most_recent": int(row["most_recent"]),
            "original_only": int(row["original_only"]),
        }

for yr in sorted(data_by_year.keys()):
    months = sorted(data_by_year[yr].keys())
    vals_recent = [data_by_year[yr][m]["most_recent"] for m in months]
    vals_orig = [data_by_year[yr][m]["original_only"] for m in months]
    lw = 2.5 if yr in ('2025', '2026') else 1.2
    alpha = 1.0 if yr in ('2025', '2026') else 0.6
    ax3a.plot([m-1 for m in months], vals_recent, color=colors_year.get(yr, 'gray'),
              linewidth=lw, alpha=alpha, label=yr, marker='o' if yr in ('2025', '2026') else None, markersize=4)
    ax3b.plot([m-1 for m in months], vals_orig, color=colors_year.get(yr, 'gray'),
              linewidth=lw, alpha=alpha, label=yr, marker='o' if yr in ('2025', '2026') else None, markersize=4)

for ax, title in [(ax3a, 'Most recent submission date'), (ax3b, 'Original submission date')]:
    ax.set_xticks(range(12))
    ax.set_xticklabels(month_labels)
    ax.set_ylabel('Submissions')
    ax.set_title(title, fontsize=13)
    ax.legend(fontsize=9, ncol=2)
    ax.grid(True, alpha=0.3)
    ax.set_ylim(0, 1300)

fig3.suptitle('arXiv hep-th: Year-over-Year Monthly Comparison', fontsize=14, y=1.01)
plt.tight_layout()
plt.savefig("/home/p.chang/arxiv_hepth_yoy.png", dpi=150)
print("Saved plot 3: arxiv_hepth_yoy.png")

print("\nAll plots saved.")
