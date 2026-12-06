
# -*- coding: utf-8 -*-
"""
SECTION 2: DATA QUALITY ASSESSMENT

Purpose:
Evaluate missing values, duplicate records, date validity,
and geographic data limitations.
"""

import pandas as pd
import os

# ------------------------------------------------------------
# 1. Project directories and dataset loading
# ------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = os.path.join(BASE_DIR, "data", "Robbery_Open_Data.csv")
TABLE_PATH = os.path.join(BASE_DIR, "outputs", "tables")

os.makedirs(TABLE_PATH, exist_ok=True)

df = pd.read_csv(DATA_PATH)

# Preserve original dimensions for reporting
original_rows, original_columns = df.shape

# ------------------------------------------------------------
# 2. Missing value assessment
# ------------------------------------------------------------

print("\n========== MISSING VALUE ASSESSMENT ==========")

missing_summary = pd.DataFrame({
    "Missing_Count": df.isna().sum(),
    "Missing_Percentage": df.isna().mean() * 100
})

missing_summary = missing_summary[
    missing_summary["Missing_Count"] > 0
].sort_values(by="Missing_Count", ascending=False)

print(missing_summary)

total_missing = int(df.isna().sum().sum())

print("\nTotal missing values:", total_missing)

# ------------------------------------------------------------
# 3. Duplicate assessment
# ------------------------------------------------------------

print("\n========== DUPLICATE ASSESSMENT ==========")

exact_duplicates = int(df.duplicated().sum())

repeated_id_records = int(
    df["EVENT_UNIQUE_ID"].duplicated().sum()
)

distinct_occurrences = int(
    df["EVENT_UNIQUE_ID"].nunique()
)

print("Exact duplicate rows:", exact_duplicates)
print("Repeated occurrence ID records:", repeated_id_records)
print("Distinct occurrence IDs:", distinct_occurrences)
print("Total dataset records:", original_rows)

# ------------------------------------------------------------
# 4. Date validation
# ------------------------------------------------------------

print("\n========== DATE VALIDATION ==========")

report_dates = pd.to_datetime(
    df["REPORT_DATE"], errors="coerce", utc=True
)

occurrence_dates = pd.to_datetime(
    df["OCC_DATE"], errors="coerce", utc=True
)

invalid_report_dates = int(report_dates.isna().sum())
invalid_occurrence_dates = int(occurrence_dates.isna().sum())

report_before_occurrence = int(
    (report_dates.notna() &
     occurrence_dates.notna() &
     (report_dates < occurrence_dates)).sum()
)

print("Invalid report dates:", invalid_report_dates)
print("Invalid occurrence dates:", invalid_occurrence_dates)
print("Report dates before occurrence dates:",
      report_before_occurrence)

print("\nOccurrence date range:")
print(occurrence_dates.min(), "to", occurrence_dates.max())

print("\nReporting date range:")
print(report_dates.min(), "to", report_dates.max())

# ------------------------------------------------------------
# 5. Geographic validation
# ------------------------------------------------------------

print("\n========== GEOGRAPHIC VALIDATION ==========")

zero_coordinates = (
    (df["LONG_WGS84"] == 0) |
    (df["LAT_WGS84"] == 0)
)

zero_coordinate_count = int(zero_coordinates.sum())

unspecified_neighbourhoods = int(
    df["HOOD_158"].eq("NSA").sum()
)

unique_neighbourhoods = int(
    df["NEIGHBOURHOOD_158"].nunique()
)

print("Records with zero coordinates:", zero_coordinate_count)
print("Unspecified neighbourhood records:",
      unspecified_neighbourhoods)
print("Unique neighbourhood values:", unique_neighbourhoods)

# ------------------------------------------------------------
# 6. Overall data quality summary
# ------------------------------------------------------------

quality_summary = pd.DataFrame({
    "Metric": [
        "Original records",
        "Original columns",
        "Total missing values",
        "Exact duplicate rows",
        "Repeated occurrence ID records",
        "Distinct occurrence IDs",
        "Invalid report dates",
        "Invalid occurrence dates",
        "Report dates before occurrence dates",
        "Records with zero coordinates",
        "Unspecified neighbourhood records"
    ],
    "Value": [
        original_rows,
        original_columns,
        total_missing,
        exact_duplicates,
        repeated_id_records,
        distinct_occurrences,
        invalid_report_dates,
        invalid_occurrence_dates,
        report_before_occurrence,
        zero_coordinate_count,
        unspecified_neighbourhoods
    ]
})

print("\n========== DATA QUALITY SUMMARY ==========")
print(quality_summary.to_string(index=False))

# ------------------------------------------------------------
# 7. Export quality assessment results
# ------------------------------------------------------------

missing_summary.to_csv(
    os.path.join(TABLE_PATH, "missing_values.csv")
)

quality_summary.to_csv(
    os.path.join(TABLE_PATH, "data_quality_summary.csv"),
    index=False
)

print("\nSection 2: Data quality assessment completed.")
