# -*- coding: utf-8 -*-

"""
SECTION 3: DATA PREPARATION
"""

import pandas as pd
import os

# ------------------------------------------------------------
# 1. Project directories
# ------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = os.path.join(BASE_DIR, "data", "Robbery_Open_Data.csv")
PROCESSED_PATH = os.path.join(BASE_DIR, "data", "processed")

os.makedirs(PROCESSED_PATH, exist_ok=True)

# ------------------------------------------------------------
# 2. Load original dataset
# ------------------------------------------------------------

df = pd.read_csv(DATA_PATH)

print("\nOriginal dataset shape:", df.shape)

# ------------------------------------------------------------
# 3. Parse date columns
# ------------------------------------------------------------

df["REPORT_DATE"] = pd.to_datetime(
    df["REPORT_DATE"], errors="coerce", utc=True
)

df["OCC_DATE"] = pd.to_datetime(
    df["OCC_DATE"], errors="coerce", utc=True
)

# ------------------------------------------------------------
# 4. Create record-level dataset
# ------------------------------------------------------------

record_df = df.copy()

# ------------------------------------------------------------
# 5. Create occurrence-level dataset
# ------------------------------------------------------------

occurrence_df = df.drop_duplicates(
    subset="EVENT_UNIQUE_ID",
    keep="first"
).copy()

# ------------------------------------------------------------
# 6. Compare datasets
# ------------------------------------------------------------

print("\n========== PREPARATION SUMMARY ==========")

print("Record-level dataset:", record_df.shape)
print("Occurrence-level dataset:", occurrence_df.shape)

print(
    "Unique occurrence IDs:",
    occurrence_df["EVENT_UNIQUE_ID"].nunique()
)

print(
    "Duplicate IDs in occurrence-level dataset:",
    occurrence_df["EVENT_UNIQUE_ID"].duplicated().sum()
)

# ------------------------------------------------------------
# 7. Save prepared datasets
# ------------------------------------------------------------

record_df.to_csv(
    os.path.join(PROCESSED_PATH, "robbery_record_level.csv"),
    index=False
)

occurrence_df.to_csv(
    os.path.join(PROCESSED_PATH, "robbery_occurrence_level.csv"),
    index=False
)

# ------------------------------------------------------------
# 8. Validate occurrence-level attribute consistency
# ------------------------------------------------------------

print("\n========== OCCURRENCE ATTRIBUTE VALIDATION ==========")

# Columns that may be relevant to incident-level analysis
check_columns = [
    "OCC_DATE",
    "OCC_YEAR",
    "DIVISION",
    "LOCATION_TYPE",
    "PREMISES_TYPE",
    "OFFENCE",
    "CSI_CATEGORY",
    "HOOD_158",
    "NEIGHBOURHOOD_158"
]

# Count distinct values per occurrence for each attribute
consistency_summary = (
    record_df.groupby("EVENT_UNIQUE_ID")[check_columns]
    .nunique(dropna=False)
)

# Count occurrences with more than one value per attribute
inconsistent_attributes = (
    consistency_summary.gt(1).sum()
    .rename("Occurrences_With_Multiple_Values")
    .to_frame()
)

print(inconsistent_attributes)

# Export validation results
inconsistent_attributes.rename_axis(
    "Attribute"
).to_csv(
    os.path.join(
        PROCESSED_PATH,
        "occurrence_attribute_consistency.csv"
    ),
    index=True
)


# ------------------------------------------------------------
# 9. Create occurrence-offence mapping
# ------------------------------------------------------------

print("\n========== OCCURRENCE-OFFENCE MAPPING ==========")

occurrence_offence_df = (
    record_df[
        ["EVENT_UNIQUE_ID", "OFFENCE", "UCR_CODE", "UCR_EXT"]
    ]
    .drop_duplicates()
    .copy()
)

print("Unique occurrence-offence combinations:",
      len(occurrence_offence_df))

print("Distinct occurrences:",
      occurrence_offence_df["EVENT_UNIQUE_ID"].nunique())

print("Distinct offence classifications:",
      occurrence_offence_df["OFFENCE"].nunique())

# Export mapping
occurrence_offence_df.to_csv(
    os.path.join(
        PROCESSED_PATH,
        "occurrence_offence_mapping.csv"
    ),
    index=False
)

print("\nPrepared datasets exported successfully.")
