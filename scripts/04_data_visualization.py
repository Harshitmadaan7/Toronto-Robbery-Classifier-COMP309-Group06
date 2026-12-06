# -*- coding: utf-8 -*-
"""
SECTION 4A: TEMPORAL VISUALIZATIONS

Purpose:
Explore temporal patterns in robbery occurrences using
the prepared occurrence-level dataset.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# ------------------------------------------------------------
# 1. Project directories
# ------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = os.path.join(
    BASE_DIR, "data", "processed",
    "robbery_occurrence_level.csv"
)

FIGURE_PATH = os.path.join(
    BASE_DIR, "outputs", "figures"
)

TABLE_PATH = os.path.join(
    BASE_DIR, "outputs", "tables"
)

os.makedirs(FIGURE_PATH, exist_ok=True)
os.makedirs(TABLE_PATH, exist_ok=True)

# ------------------------------------------------------------
# 2. Visualization style
# ------------------------------------------------------------

sns.set_theme(
    style="whitegrid",
    context="notebook",
    font_scale=1.05
)

plt.rcParams["figure.figsize"] = (12, 6)
plt.rcParams["figure.dpi"] = 120
plt.rcParams["savefig.dpi"] = 300
plt.rcParams["axes.titleweight"] = "bold"
plt.rcParams["axes.titlesize"] = 16
plt.rcParams["axes.labelsize"] = 11

# ------------------------------------------------------------
# 3. Load occurrence-level dataset
# ------------------------------------------------------------

df = pd.read_csv(DATA_PATH, low_memory=False)

print("\n========== TEMPORAL VISUALIZATION ==========")

print("Dataset shape:", df.shape)

# Clean categorical date fields
df["OCC_MONTH"] = df["OCC_MONTH"].astype("string").str.strip()
df["OCC_DOW"] = df["OCC_DOW"].astype("string").str.strip()

df["OCC_YEAR"] = pd.to_numeric(
    df["OCC_YEAR"], errors="coerce"
)

df["OCC_HOUR"] = pd.to_numeric(
    df["OCC_HOUR"], errors="coerce"
)

# Keep occurrences from 2014 onwards for the main analysis
analysis_df = df[df["OCC_YEAR"] >= 2014].copy()

print("Occurrences from 2014 onwards:", len(analysis_df))

pre_2014_count = int((df["OCC_YEAR"] < 2014).sum())

print("Occurrences before 2014:", pre_2014_count)

# ------------------------------------------------------------
# 4. Helper function for saving charts
# ------------------------------------------------------------

def save_figure(filename):
    plt.tight_layout()
    plt.savefig(
        os.path.join(FIGURE_PATH, filename),
        dpi=300,
        bbox_inches="tight"
    )
    plt.show()
    plt.close()

# ------------------------------------------------------------
# 5. Annual robbery occurrence trend
# ------------------------------------------------------------

annual_counts = (
    analysis_df.groupby("OCC_YEAR")
    .size()
    .reset_index(name="Occurrences")
)

annual_counts["OCC_YEAR"] = annual_counts["OCC_YEAR"].astype(int)

print("\n========== ANNUAL OCCURRENCE COUNTS ==========")
print(annual_counts.to_string(index=False))

plt.figure(figsize=(12, 6))

ax = sns.lineplot(
    data=annual_counts,
    x="OCC_YEAR",
    y="Occurrences",
    marker="o",
    linewidth=2.5,
    markersize=8
)

ax.set_title(
    "Annual Robbery Occurrences in Toronto (2014–2026)",
    pad=18
)

ax.set_xlabel("Occurrence Year")
ax.set_ylabel("Number of Unique Occurrences")

ax.set_xticks(annual_counts["OCC_YEAR"])
ax.tick_params(axis="x", rotation=45)

ax.annotate(
    "2026: data through September 30",
    xy=(2026, annual_counts.iloc[-1]["Occurrences"]),
    xytext=(-145, 25),
    textcoords="offset points",
    arrowprops={"arrowstyle": "->"}
)

save_figure("01_annual_robbery_trend.png")

# Export annual summary
annual_counts.to_csv(
    os.path.join(TABLE_PATH, "annual_occurrence_counts.csv"),
    index=False
)

# ------------------------------------------------------------
# 6. Monthly occurrence pattern
# Use complete years 2014–2025
# ------------------------------------------------------------

complete_years_df = analysis_df[
    analysis_df["OCC_YEAR"].between(2014, 2025)
].copy()

month_order = [
    "January", "February", "March", "April",
    "May", "June", "July", "August",
    "September", "October", "November", "December"
]

monthly_year_counts = (
    complete_years_df
    .groupby(["OCC_YEAR", "OCC_MONTH"])
    .size()
    .reset_index(name="Occurrences")
)

monthly_counts = (
    monthly_year_counts
    .groupby("OCC_MONTH")["Occurrences"]
    .mean()
    .reindex(month_order)
    .reset_index()
)

monthly_counts.columns = [
    "Month", "Average_Occurrences"
]

print("\n========== AVERAGE MONTHLY OCCURRENCES ==========")
print(monthly_counts.to_string(index=False))

plt.figure(figsize=(12, 6))

ax = sns.barplot(
    data=monthly_counts,
    x="Month",
    y="Average_Occurrences",
    order=month_order
)

ax.set_title(
    "Average Monthly Robbery Occurrences (2014–2025)",
    pad=18
)

ax.set_xlabel("Month")
ax.set_ylabel("Average Occurrences per Year")

ax.tick_params(axis="x", rotation=35)

save_figure("02_monthly_robbery_pattern.png")

monthly_counts.to_csv(
    os.path.join(TABLE_PATH, "monthly_occurrence_pattern.csv"),
    index=False
)

# ------------------------------------------------------------
# 7. Occurrences by day of the week
# ------------------------------------------------------------

weekday_order = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]

weekday_counts = (
    analysis_df["OCC_DOW"]
    .value_counts()
    .reindex(weekday_order)
    .fillna(0)
    .reset_index()
)

weekday_counts.columns = ["Weekday", "Occurrences"]

print("\n========== WEEKDAY OCCURRENCES ==========")
print(weekday_counts.to_string(index=False))

plt.figure(figsize=(11, 6))

ax = sns.barplot(
    data=weekday_counts,
    x="Weekday",
    y="Occurrences"
)

ax.set_title(
    "Robbery Occurrences by Day of the Week",
    pad=18
)

ax.set_xlabel("Day of the Week")
ax.set_ylabel("Number of Unique Occurrences")

save_figure("03_weekday_robbery_pattern.png")

weekday_counts.to_csv(
    os.path.join(TABLE_PATH, "weekday_occurrence_counts.csv"),
    index=False
)

# ------------------------------------------------------------
# 8. Occurrences by hour
# ------------------------------------------------------------

hour_counts = (
    analysis_df["OCC_HOUR"]
    .value_counts()
    .reindex(range(24))
    .fillna(0)
    .sort_index()
    .reset_index()
)

hour_counts.columns = ["Hour", "Occurrences"]

print("\n========== HOURLY OCCURRENCES ==========")
print(hour_counts.to_string(index=False))

plt.figure(figsize=(13, 6))

ax = sns.barplot(
    data=hour_counts,
    x="Hour",
    y="Occurrences"
)

ax.set_title(
    "Robbery Occurrences by Hour of the Day",
    pad=18
)

ax.set_xlabel("Hour of Day (24-hour format)")
ax.set_ylabel("Number of Unique Occurrences")

ax.set_xticks(range(24))

save_figure("04_hourly_robbery_pattern.png")

hour_counts.to_csv(
    os.path.join(TABLE_PATH, "hourly_occurrence_counts.csv"),
    index=False
)

# ------------------------------------------------------------
# 9. Weekday and hour heatmap
# ------------------------------------------------------------

heatmap_data = (
    analysis_df
    .pivot_table(
        index="OCC_DOW",
        columns="OCC_HOUR",
        values="EVENT_UNIQUE_ID",
        aggfunc="count",
        fill_value=0
    )
    .reindex(index=weekday_order, columns=range(24))
)

print("\n========== WEEKDAY-HOUR HEATMAP DATA ==========")
print(heatmap_data)

plt.figure(figsize=(16, 7))

sns.heatmap(
    heatmap_data,
    cmap="YlOrRd",
    linewidths=0.3,
    annot=False,
    cbar_kws={"label": "Number of Occurrences"}
)

plt.title(
    "Robbery Occurrences by Weekday and Hour",
    pad=18,
    fontweight="bold"
)

plt.xlabel("Hour of Day (24-hour format)")
plt.ylabel("Day of the Week")

save_figure("05_weekday_hour_heatmap.png")

heatmap_data.to_csv(
    os.path.join(TABLE_PATH, "weekday_hour_heatmap_data.csv")
)


# ------------------------------------------------------------
# 4. Top 10 neighbourhoods
# ------------------------------------------------------------

neighbourhood_df = df[
    df["NEIGHBOURHOOD_158"].notna() &
    (df["NEIGHBOURHOOD_158"] != "NSA")
].copy()

neighbourhood_counts = (
    neighbourhood_df
    .groupby(
        ["HOOD_158", "NEIGHBOURHOOD_158"]
    )
    .size()
    .reset_index(name="Occurrences")
    .sort_values("Occurrences", ascending=False)
)

top_10_neighbourhoods = neighbourhood_counts.head(10)

print("\n========== TOP 10 NEIGHBOURHOODS ==========")

print(
    top_10_neighbourhoods.to_string(index=False)
)

# Calculate percentage of all occurrences with specified neighbourhoods
total_specified_neighbourhood = neighbourhood_counts[
    "Occurrences"
].sum()

top_10_share = (
    top_10_neighbourhoods["Occurrences"].sum()
    / total_specified_neighbourhood
) * 100

print(
    f"\nTop 10 neighbourhood share: {top_10_share:.2f}%"
)

# Plot
plt.figure(figsize=(12, 7))

ax = sns.barplot(
    data=top_10_neighbourhoods,
    x="Occurrences",
    y="NEIGHBOURHOOD_158",
    hue="NEIGHBOURHOOD_158",
    palette="Blues_r",
    legend=False
)

ax.set_title(
    "Top 10 Toronto Neighbourhoods by Robbery Occurrences",
    pad=18
)

ax.set_xlabel("Number of Unique Robbery Occurrences")
ax.set_ylabel("Neighbourhood")

for container in ax.containers:
    ax.bar_label(
        container,
        fmt="%.0f",
        padding=4
    )

plt.tight_layout()

plt.savefig(
    os.path.join(
        FIGURE_PATH,
        "06_top_10_neighbourhoods.png"
    ),
    dpi=300,
    bbox_inches="tight"
)

plt.show()
plt.close()

# Export table
top_10_neighbourhoods.to_csv(
    os.path.join(
        TABLE_PATH,
        "top_10_neighbourhoods.csv"
    ),
    index=False
)

# ------------------------------------------------------------
# 5. Robbery occurrences by police division
# ------------------------------------------------------------

division_counts = (
    df["DIVISION"]
    .dropna()
    .value_counts()
    .sort_index()
    .reset_index()
)

division_counts.columns = [
    "Division",
    "Occurrences"
]

division_counts = division_counts.sort_values(
    "Occurrences",
    ascending=False
)

print("\n========== OCCURRENCES BY POLICE DIVISION ==========")

print(division_counts.to_string(index=False))

# Plot
plt.figure(figsize=(12, 7))

ax = sns.barplot(
    data=division_counts,
    x="Occurrences",
    y="Division",
    hue="Division",
    palette="crest",
    legend=False
)

ax.set_title(
    "Robbery Occurrences by Toronto Police Division",
    pad=18
)

ax.set_xlabel("Number of Unique Robbery Occurrences")
ax.set_ylabel("Police Division")

for container in ax.containers:
    ax.bar_label(
        container,
        fmt="%.0f",
        padding=4
    )

plt.tight_layout()

plt.savefig(
    os.path.join(
        FIGURE_PATH,
        "07_robbery_by_police_division.png"
    ),
    dpi=300,
    bbox_inches="tight"
)

plt.show()
plt.close()

# Export table
division_counts.to_csv(
    os.path.join(
        TABLE_PATH,
        "robbery_by_police_division.csv"
    ),
    index=False
)

# ------------------------------------------------------------
# 6. Completion summary
# ------------------------------------------------------------

print("\n========== GEOGRAPHIC ANALYSIS SUMMARY ==========")

print("Neighbourhoods analysed:",
      neighbourhood_counts.shape[0])

print("Police divisions analysed:",
      division_counts.shape[0])

print("Top 10 neighbourhood share:",
      f"{top_10_share:.2f}%")
# ------------------------------------------------------------
# 10. Completion summary
# ------------------------------------------------------------

print("\n========== VISUALIZATION EXPORT SUMMARY ==========")

print("Charts generated: 5")
print("Figure directory:", FIGURE_PATH)
print("Table directory:", TABLE_PATH)

print("\nTemporal visualization completed.")
