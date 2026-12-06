
"""
SECTION 1: DATA PROFILING

Purpose:
Understand the structure, variables, descriptive statistics,
and occurrence-level characteristics of the dataset.
"""

import pandas as pd
import os

# ------------------------------------------------------------
# 1. Project directories
# ------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = os.path.join(BASE_DIR, "data", "Robbery_Open_Data.csv")
TABLE_PATH = os.path.join(BASE_DIR, "outputs", "tables")

os.makedirs(TABLE_PATH, exist_ok=True)

# ------------------------------------------------------------
# 2. Load dataset
# ------------------------------------------------------------

df = pd.read_csv(DATA_PATH)

# ------------------------------------------------------------
# 3. Dataset overview
# ------------------------------------------------------------

print("\n========== DATASET OVERVIEW ==========")

print("Dataset dimensions:", df.shape)
print("Total records:", len(df))
print("Total columns:", len(df.columns))

print("\nColumn names:")
print(df.columns.tolist())

print("\n========== DATASET INFORMATION ==========")
df.info()

# ------------------------------------------------------------
# 4. Memory and data types
# ------------------------------------------------------------

memory_usage = df.memory_usage(deep=True).sum()

print("\nMemory usage:")
print(f"{memory_usage / (1024 ** 2):.2f} MB")

print("\n========== DATA TYPES ==========")
print(df.dtypes)

# ------------------------------------------------------------
# 5. Descriptive statistics
# ------------------------------------------------------------

numerical_summary = df.describe().T

categorical_summary = df.describe(
    include=["str", "object"]
).T

print("\n========== NUMERICAL SUMMARY ==========")
print(numerical_summary)

print("\n========== CATEGORICAL SUMMARY ==========")
print(categorical_summary)

# ------------------------------------------------------------
# 6. Cardinality assessment
# ------------------------------------------------------------

unique_summary = pd.DataFrame({
    "Unique_Values": df.nunique(),
    "Total_Records": len(df),
    "Uniqueness_Percentage": df.nunique() / len(df) * 100
})

unique_summary = unique_summary.sort_values(
    by="Unique_Values",
    ascending=False
)

print("\n========== CARDINALITY ASSESSMENT ==========")
print(unique_summary)

# ------------------------------------------------------------
# 7. Occurrence and exact duplicate overview
# ------------------------------------------------------------

print("\n========== RECORD AND OCCURRENCE OVERVIEW ==========")

print("Total records:", len(df))
print("Distinct occurrence IDs:", df["EVENT_UNIQUE_ID"].nunique())
print("Repeated occurrence ID records:",
      df["EVENT_UNIQUE_ID"].duplicated().sum())
print("Exact duplicate rows:", df.duplicated().sum())

# ------------------------------------------------------------
# 8. Export profiling results
# ------------------------------------------------------------

numerical_summary.to_csv(
    os.path.join(TABLE_PATH, "numerical_summary.csv")
)

categorical_summary.to_csv(
    os.path.join(TABLE_PATH, "categorical_summary.csv")
)

unique_summary.to_csv(
    os.path.join(TABLE_PATH, "cardinality_summary.csv")
)

print("\nSection 1: Data profiling completed.")
