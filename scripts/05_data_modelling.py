# -*- coding: utf-8 -*-
"""
SECTION 5: DATA MODELLING, FEATURE ENGINEERING, FEATURE SELECTION & CLASS BALANCING

Purpose:
1. Audit offence occurrence counts (identifying the highest-occurrence offence
   and quantifying class imbalance, per professor feedback).
2. Consolidate rare classes (< 500 occurrences) into 'Robbery - Other'.
3. Clean missing/sentinel values and engineer occurrence-time & spatial features
   without target leakage (excluding UCR_CODE, UCR_EXT, REPORT_* post-event fields,
   identifiers, and redundant Mercator / legacy neighbourhood columns).
4. Split into stratified Train (80%) and Test (20%) BEFORE fitting any
   imputers, encoders, scalers, feature selectors, or resamplers.
5. Perform feature selection analysis on the training set only.
6. Balance the training set using SMOTE and RandomOverSampler (while keeping
   the held-out test set in its natural imbalanced distribution).
7. Save modelling artifacts, tables, and visualizations for model building & evaluation.
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import pickle
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler, LabelEncoder
from sklearn.feature_selection import mutual_info_classif, SelectFromModel
from sklearn.ensemble import ExtraTreesClassifier
from imblearn.over_sampling import SMOTE, RandomOverSampler

# ------------------------------------------------------------
# 1. Project directories and style configuration
# ------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DATA_PATH = os.path.join(BASE_DIR, "data", "Robbery_Open_Data.csv")
OCC_DATA_PATH = os.path.join(BASE_DIR, "data", "processed", "robbery_occurrence_level.csv")
PROCESSED_PATH = os.path.join(BASE_DIR, "data", "processed")
FIGURE_PATH = os.path.join(BASE_DIR, "outputs", "figures")
TABLE_PATH = os.path.join(BASE_DIR, "outputs", "tables")
MODEL_PATH = os.path.join(BASE_DIR, "models")

for path in [PROCESSED_PATH, FIGURE_PATH, TABLE_PATH, MODEL_PATH]:
    os.makedirs(path, exist_ok=True)

sns.set_theme(style="whitegrid", context="notebook", font_scale=1.02)
RANDOM_STATE = 42
RARE_CLASS_THRESHOLD = 500

# ------------------------------------------------------------
# 2. Audit offence occurrences (Addressing Professor Feedback)
# ------------------------------------------------------------
print("\n========== SECTION 5A: OFFENCE OCCURRENCE AUDIT ==========")

raw_df = pd.read_csv(RAW_DATA_PATH, low_memory=False)
occ_df = pd.read_csv(OCC_DATA_PATH, low_memory=False)

record_counts = raw_df["OFFENCE"].value_counts().rename("Record_Level_Count")
occ_counts = occ_df["OFFENCE"].value_counts().rename("Occurrence_Level_Count")
unique_event_counts = (
    raw_df.groupby("OFFENCE")["EVENT_UNIQUE_ID"]
    .nunique()
    .rename("Unique_Events_With_Offence")
)

audit_df = (
    pd.concat([record_counts, occ_counts, unique_event_counts], axis=1)
    .fillna(0)
    .astype(int)
    .sort_values(by="Occurrence_Level_Count", ascending=False)
)
audit_df["Occurrence_Share_Pct"] = (
    audit_df["Occurrence_Level_Count"] / len(occ_df) * 100
).round(2)
audit_df["Below_500_Threshold"] = audit_df["Occurrence_Level_Count"] < RARE_CLASS_THRESHOLD

highest_offence = audit_df.index[0]
highest_count = int(audit_df.iloc[0]["Occurrence_Level_Count"])
lowest_offence = audit_df.index[-1]
lowest_count = int(audit_df.iloc[-1]["Occurrence_Level_Count"])
imbalance_ratio_raw = highest_count / max(lowest_count, 1)

print(audit_df.to_string())
print(f"\nHighest occurrence offence: {highest_offence} ({highest_count} occurrences, "
      f"{audit_df.iloc[0]['Occurrence_Share_Pct']}%)")
print(f"Lowest occurrence offence:  {lowest_offence} ({lowest_count} occurrences)")
print(f"Raw imbalance ratio (max/min): {imbalance_ratio_raw:.1f}:1")

audit_df.reset_index().rename(columns={"index": "OFFENCE"}).to_csv(
    os.path.join(TABLE_PATH, "offence_occurrence_audit.csv"), index=False
)

# ------------------------------------------------------------
# 3. Data cleaning & leakage-free feature engineering
# ------------------------------------------------------------
print("\n========== SECTION 5B: DATA CLEANING & FEATURE ENGINEERING ==========")


def clean_and_engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Clean raw occurrence columns and build leak-free occurrence-time features."""
    out = df.copy()

    # Strip trailing/leading whitespace on string categoricals
    str_cols = [
        "OCC_MONTH", "OCC_DOW", "DIVISION",
        "LOCATION_TYPE", "PREMISES_TYPE", "NEIGHBOURHOOD_158"
    ]
    for col in str_cols:
        out[col] = out[col].astype("string").str.strip()

    # Recover missing OCC_* temporal fields from OCC_DATE if available
    occ_dt = pd.to_datetime(out["OCC_DATE"], errors="coerce", utc=True)
    if out["OCC_YEAR"].isna().any():
        out["OCC_YEAR"] = out["OCC_YEAR"].fillna(occ_dt.dt.year)
    if out["OCC_DAY"].isna().any():
        out["OCC_DAY"] = out["OCC_DAY"].fillna(occ_dt.dt.day)
    if out["OCC_DOY"].isna().any():
        out["OCC_DOY"] = out["OCC_DOY"].fillna(occ_dt.dt.day_of_year)
    if out["OCC_MONTH"].isna().any():
        out["OCC_MONTH"] = out["OCC_MONTH"].fillna(occ_dt.dt.month_name())
    if out["OCC_DOW"].isna().any():
        out["OCC_DOW"] = out["OCC_DOW"].fillna(occ_dt.dt.day_name())

    # Convert numeric fields cleanly
    for col in ["OCC_YEAR", "OCC_DAY", "OCC_DOY", "OCC_HOUR", "LONG_WGS84", "LAT_WGS84"]:
        out[col] = pd.to_numeric(out[col], errors="coerce")

    # Missing/sentinel indicators before replacing (0, 0) coordinates with NaN
    out["IS_ZERO_COORDS"] = (
        (out["LONG_WGS84"] == 0) | (out["LAT_WGS84"] == 0)
    ).astype(int)
    out["IS_NSA_HOOD"] = (out["NEIGHBOURHOOD_158"] == "NSA").astype(int)
    out["IS_MISSING_LOC_TYPE"] = out["LOCATION_TYPE"].isna().astype(int)

    # Replace artificial (0, 0) coordinates with NaN so median imputer fits Toronto centroid
    out.loc[out["LONG_WGS84"] == 0, "LONG_WGS84"] = np.nan
    out.loc[out["LAT_WGS84"] == 0, "LAT_WGS84"] = np.nan

    # Cyclical temporal encodings
    month_map = {
        "January": 1, "February": 2, "March": 3, "April": 4,
        "May": 5, "June": 6, "July": 7, "August": 8,
        "September": 9, "October": 10, "November": 11, "December": 12
    }
    month_num = out["OCC_MONTH"].map(month_map).fillna(occ_dt.dt.month)
    out["HOUR_SIN"] = np.sin(2 * np.pi * out["OCC_HOUR"] / 24.0)
    out["HOUR_COS"] = np.cos(2 * np.pi * out["OCC_HOUR"] / 24.0)
    out["MONTH_SIN"] = np.sin(2 * np.pi * month_num / 12.0)
    out["MONTH_COS"] = np.cos(2 * np.pi * month_num / 12.0)
    out["DOY_SIN"] = np.sin(2 * np.pi * out["OCC_DOY"] / 366.0)
    out["DOY_COS"] = np.cos(2 * np.pi * out["OCC_DOY"] / 366.0)

    # Domain temporal indicators
    out["IS_WEEKEND"] = out["OCC_DOW"].isin(["Saturday", "Sunday"]).astype(int)
    out["TIME_OF_DAY"] = pd.cut(
        out["OCC_HOUR"],
        bins=[-1, 5, 11, 17, 23],
        labels=["Late_Night", "Morning", "Afternoon", "Evening"]
    ).astype("string")

    # Fill missing LOCATION_TYPE explicitly as 'Unknown' (preserves missingness signal)
    out["LOCATION_TYPE"] = out["LOCATION_TYPE"].fillna("Unknown")

    # Convert pandas StringDtype to object for full sklearn OneHotEncoder compatibility
    for col in str_cols + ["TIME_OF_DAY"]:
        out[col] = out[col].astype(object).where(out[col].notna(), np.nan)

    return out


clean_df = clean_and_engineer_features(occ_df)

# Consolidate rare target classes (< 500 occurrences) into 'Robbery - Other'
rare_classes = audit_df[audit_df["Below_500_Threshold"]].index.tolist()
print(f"Merging {len(rare_classes)} rare classes (< {RARE_CLASS_THRESHOLD} occurrences) "
      f"into 'Robbery - Other': {rare_classes}")

clean_df["TARGET_OFFENCE"] = clean_df["OFFENCE"].replace(
    {cls: "Robbery - Other" for cls in rare_classes}
)

consolidated_counts = clean_df["TARGET_OFFENCE"].value_counts()
print("\nConsolidated 9-class distribution (before train/test split):")
print(consolidated_counts)
consolidated_ratio = consolidated_counts.iloc[0] / consolidated_counts.iloc[-1]
print(f"Consolidated imbalance ratio (max/min): {consolidated_ratio:.2f}:1")

# Define leak-free feature set (drop identifiers, UCR target codes, REPORT_* post-event fields,
# redundant Mercator x/y and deprecated HOOD_140/NEIGHBOURHOOD_140)
NUMERIC_FEATURES = [
    "OCC_YEAR", "OCC_DAY", "OCC_DOY", "OCC_HOUR",
    "LONG_WGS84", "LAT_WGS84",
    "HOUR_SIN", "HOUR_COS", "MONTH_SIN", "MONTH_COS", "DOY_SIN", "DOY_COS",
    "IS_WEEKEND", "IS_ZERO_COORDS", "IS_NSA_HOOD", "IS_MISSING_LOC_TYPE"
]
LOW_CARD_CAT_FEATURES = ["OCC_MONTH", "OCC_DOW", "TIME_OF_DAY", "DIVISION", "PREMISES_TYPE"]
HIGH_CARD_CAT_FEATURES = ["LOCATION_TYPE", "NEIGHBOURHOOD_158"]
ALL_INPUT_FEATURES = NUMERIC_FEATURES + LOW_CARD_CAT_FEATURES + HIGH_CARD_CAT_FEATURES

X = clean_df[ALL_INPUT_FEATURES].copy()
label_encoder = LabelEncoder()
y = pd.Series(
    label_encoder.fit_transform(clean_df["TARGET_OFFENCE"]),
    index=clean_df.index,
    name="TARGET_OFFENCE_ENCODED"
)
class_names = list(label_encoder.classes_)

print(f"\nInput feature matrix shape: {X.shape}")
print(f"Number of target classes: {len(class_names)}")

# ------------------------------------------------------------
# 4. Stratified Train / Test Split (BEFORE any fitting or resampling!)
# ------------------------------------------------------------
print("\n========== SECTION 5C: TRAIN / TEST SPLIT (80/20 STRATIFIED) ==========")

X_train_raw, X_test_raw, y_train, y_test = train_test_split(
    X, y,
    test_size=0.20,
    random_state=RANDOM_STATE,
    stratify=y
)

print(f"Training set shape: {X_train_raw.shape} ({len(X_train_raw) / len(X) * 100:.1f}%)")
print(f"Test set shape:     {X_test_raw.shape} ({len(X_test_raw) / len(X) * 100:.1f}%)")

# ------------------------------------------------------------
# 5. Preprocessing Pipeline (Fit ONLY on Training Set!)
# ------------------------------------------------------------
print("\n========== SECTION 5D: PREPROCESSING PIPELINE ==========")

numeric_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

low_card_cat_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False))
])

# min_frequency=15 groups extremely sparse location/neighbourhood tails cleanly
high_card_cat_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("onehot", OneHotEncoder(
        handle_unknown="ignore",
        min_frequency=15,
        sparse_output=False
    ))
])

preprocessor = ColumnTransformer(
    transformers=[
        ("num", numeric_transformer, NUMERIC_FEATURES),
        ("cat_low", low_card_cat_transformer, LOW_CARD_CAT_FEATURES),
        ("cat_high", high_card_cat_transformer, HIGH_CARD_CAT_FEATURES),
    ],
    remainder="drop"
)

X_train_proc = preprocessor.fit_transform(X_train_raw)
X_test_proc = preprocessor.transform(X_test_raw)
feature_names = list(preprocessor.get_feature_names_out())

print(f"Preprocessed training matrix shape: {X_train_proc.shape}")
print(f"Preprocessed test matrix shape:     {X_test_proc.shape}")

# ------------------------------------------------------------
# 6. Feature Selection Analysis (Fit ONLY on Training Set!)
# ------------------------------------------------------------
print("\n========== SECTION 5E: FEATURE SELECTION ==========")

mi_scores = mutual_info_classif(
    X_train_proc, y_train, random_state=RANDOM_STATE
)
et_selector_model = ExtraTreesClassifier(
    n_estimators=150,
    class_weight="balanced",
    random_state=RANDOM_STATE,
    n_jobs=-1
)
et_selector_model.fit(X_train_proc, y_train)

selector = SelectFromModel(et_selector_model, threshold="median", prefit=True)
selected_mask = selector.get_support()
selected_feature_names = [f for f, keep in zip(feature_names, selected_mask) if keep]

feature_ranking_df = pd.DataFrame({
    "Feature": feature_names,
    "Mutual_Information": mi_scores,
    "ExtraTrees_Importance": et_selector_model.feature_importances_,
    "Selected_Median_Threshold": selected_mask
}).sort_values(by="ExtraTrees_Importance", ascending=False)

feature_ranking_df.to_csv(
    os.path.join(TABLE_PATH, "feature_selection_scores.csv"), index=False
)

print(f"Total encoded features: {len(feature_names)}")
print(f"Selected features (above median importance): {len(selected_feature_names)}")
print("\nTop 15 most predictive features:")
print(feature_ranking_df.head(15).to_string(index=False))

# Plot top 20 features with clean readable names
top_20 = feature_ranking_df.head(20).iloc[::-1].copy()
clean_labels = (
    top_20["Feature"]
    .str.replace(r"^(num__|cat_low__|cat_high__)", "", regex=True)
    .apply(lambda s: s if len(s) <= 46 else s[:43] + "...")
)
fig, ax = plt.subplots(figsize=(12, 7.5))
ax.barh(clean_labels, top_20["ExtraTrees_Importance"], color="#2b6cb0")
ax.set_title("Top 20 Features (ExtraTrees Importance on Train Set)",
             fontsize=13, fontweight="bold", pad=12, loc="right")
ax.set_xlabel("Feature Importance Score")
ax.set_ylabel("Feature")
plt.tight_layout()
plt.savefig(os.path.join(FIGURE_PATH, "09_feature_selection_importance.png"),
            dpi=300, bbox_inches="tight")
plt.close()

# ------------------------------------------------------------
# 7. Managing Imbalanced Classes (Training Set ONLY!)
# ------------------------------------------------------------
print("\n========== SECTION 5F: CLASS BALANCING (SMOTE & RANDOM OVERSAMPLING) ==========")

smote = SMOTE(random_state=RANDOM_STATE, k_neighbors=5)
X_train_smote, y_train_smote = smote.fit_resample(X_train_proc, y_train)

ros = RandomOverSampler(random_state=RANDOM_STATE)
X_train_ros, y_train_ros = ros.fit_resample(X_train_proc, y_train)

train_before_counts = pd.Series(y_train).map(lambda idx: class_names[idx]).value_counts()
train_smote_counts = pd.Series(y_train_smote).map(lambda idx: class_names[idx]).value_counts()
test_counts = pd.Series(y_test).map(lambda idx: class_names[idx]).value_counts()

balance_summary = pd.DataFrame({
    "Train_Before_Balancing": train_before_counts,
    "Train_After_SMOTE": train_smote_counts,
    "Test_Untouched": test_counts
}).loc[train_before_counts.index]

print("\nClass counts before vs after balancing:")
print(balance_summary.to_string())
balance_summary.reset_index().rename(columns={"index": "OFFENCE"}).to_csv(
    os.path.join(TABLE_PATH, "consolidated_class_distribution.csv"), index=False
)

# Plot 3-panel class imbalance & balancing figure
fig, axes = plt.subplots(1, 3, figsize=(19, 6))

raw_plot = audit_df["Occurrence_Level_Count"].sort_values(ascending=True)
colors_raw = ["#d9534f" if v < RARE_CLASS_THRESHOLD else "#2b6cb0" for v in raw_plot.values]
axes[0].barh(raw_plot.index, raw_plot.values, color=colors_raw)
axes[0].axvline(RARE_CLASS_THRESHOLD, color="black", linestyle="--", linewidth=1.2,
                label=f"Rare Threshold ({RARE_CLASS_THRESHOLD})")
axes[0].set_title("1. Raw 14-Class Occurrence Counts\n(Highest: Mugging = 8,356)", fontweight="bold")
axes[0].set_xlabel("Occurrences")
axes[0].legend(loc="lower right")

train_plot = train_before_counts.sort_values(ascending=True)
axes[1].barh(train_plot.index, train_plot.values, color="#e67e22")
axes[1].set_title(f"2. Train Set Before Balancing\n(9 Classes, Ratio {train_plot.max()/train_plot.min():.1f}:1)",
                  fontweight="bold")
axes[1].set_xlabel("Training Samples")

smote_plot = train_smote_counts.reindex(train_plot.index)
axes[2].barh(smote_plot.index, smote_plot.values, color="#2ca02c")
axes[2].set_title(f"3. Train Set After SMOTE Balancing\n(All 9 Classes = {int(smote_plot.iloc[0]):,} each)",
                  fontweight="bold")
axes[2].set_xlabel("Balanced Training Samples")

plt.tight_layout()
plt.savefig(os.path.join(FIGURE_PATH, "08_offence_class_imbalance_before_after.png"), dpi=300)
plt.close()

# ------------------------------------------------------------
# 8. Export modelling artifacts for Section 6 & 7
# ------------------------------------------------------------
modelling_bundle = {
    "X_train_raw": X_train_raw,
    "X_test_raw": X_test_raw,
    "X_train_proc": X_train_proc,
    "X_test_proc": X_test_proc,
    "X_train_smote": X_train_smote,
    "y_train_smote": np.asarray(y_train_smote),
    "X_train_ros": X_train_ros,
    "y_train_ros": np.asarray(y_train_ros),
    "y_train": np.asarray(y_train),
    "y_test": np.asarray(y_test),
    "preprocessor": preprocessor,
    "label_encoder": label_encoder,
    "class_names": class_names,
    "feature_names": feature_names,
    "selected_mask": selected_mask,
    "selected_feature_names": selected_feature_names,
    "input_features": ALL_INPUT_FEATURES,
    "numeric_features": NUMERIC_FEATURES,
    "categorical_features": LOW_CARD_CAT_FEATURES + HIGH_CARD_CAT_FEATURES,
    "rare_classes_merged": rare_classes,
}

bundle_path = os.path.join(PROCESSED_PATH, "modelling_splits.pkl")
with open(bundle_path, "wb") as f:
    pickle.dump(modelling_bundle, f)

print(f"\nSaved modelling bundle to: {bundle_path}")
print("Section 5: Data modelling completed successfully.")
