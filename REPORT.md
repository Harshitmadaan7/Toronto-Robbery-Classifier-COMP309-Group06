# COMP309 Group Project 2 Report — Toronto Robbery Offence Classification & Risk Prediction API

**Group:** Group 06  
**Dataset:** Toronto Police Service (TPS) Public Safety Data Portal — Robbery Open Data (`Robbery_Open_Data.csv`)  
**Documentation Reference:** `documentation/PSDP_Open_Data_Documentation.pdf`

---

## 1. Executive Summary

Public safety teams and Toronto residents benefit from understanding not only *where* and *when* robberies occur, but also *which specific robbery offence type* is most likely under given temporal and environmental conditions. Using official Toronto Police Service (TPS) Robbery Open Data spanning **41,542 raw records** (**32,797 distinct occurrences**, predominantly 2014–September 2026), Group 06 built a complete, leak-free supervised machine learning pipeline and deployed it as a **Flask REST API and interactive web application**.

During initial exploration and professor review, we identified severe class imbalance across the 14 raw `OFFENCE` categories—ranging from **8,356 occurrences (`25.48%`)** for **`Robbery - Mugging`** down to **2 occurrences (`0.01%`)** for **`Robbery To Steal Firearm`** (a **4,178:1** raw imbalance ratio). To build a statistically stable classifier, we merged the five ultra-rare classes (`< 500` occurrences) into `Robbery - Other` (9 consolidated classes, **8.97:1** ratio), performed a strict **80/20 stratified split before any preprocessing**, engineered **23 leak-free occurrence-time and spatial features** (`255` one-hot encoded columns), and balanced the training set exclusively using **SMOTE** (`6,685` samples per class; `60,165` training rows).

Across **17 evaluated configurations** (Logistic Regression, Decision Trees, Random Forests, Extra Trees, HistGradientBoosting, and a Majority Baseline—plus 5-fold stratified cross-validation and hyperparameter tuning), **`HistGradientBoosting (SMOTE - Tuned)`** achieved the strongest overall generalization on the untouched `6,560`-row test set:
- **Macro OvR ROC-AUC:** `0.8026` (reaching `0.9909` for Financial Institute, `0.9639` for Home Invasion, `0.9514` for Business, and `0.8804` for Vehicle Jacking)
- **Macro F1-Score:** `0.3989` (95% CI: `[0.3863, 0.4108]`) vs `0.0451` majority baseline
- **Weighted F1-Score:** `0.3967`
- **Top-1 Test Accuracy:** `43.03%` (3.9× better than 9-class random guessing at `11.11%` and +17.56 percentage points above the `25.47%` majority baseline)
- **Top-3 Risk Accuracy (API batch of 200 unseen test rows):** **`80.50%` (`161/200`)**

The selected model is serialized via Python's `pickle` module (`models/best_robbery_model.pkl`) and served through a Flask API (`app.py`) with a responsive, accessible Jinja2 frontend (`templates/index.html`) and Postman test suite.

---

## 2. Overview of Solution

Our end-to-end architecture follows modular production ML practices:
1. **Data Profiling, Quality & EDA (`scripts/01`–`04`):** Evaluated schema, duplicates, missing values, date validity, and temporal/spatial patterns (`outputs/figures/01`–`07`).
2. **Data Modelling & Balancing (`scripts/05_data_modelling.py`):** Audited offence occurrence counts, consolidated rare classes, removed leaking/post-event columns, engineered cyclical temporal and coordinate missingness features, split 80/20 stratified, fitted `ColumnTransformer`, ranked features, and applied `SMOTE` and `RandomOverSampler` strictly to the training split.
3. **Model Building & Hyperparameter Optimization (`scripts/06_model_building.py`, `06b_hyperparameter_tuning.py`):** Trained 13 baseline/balanced models, ran leak-free 5-fold CV inside `ImbPipeline`, tuned 4 SMOTE algorithms via `RandomizedSearchCV` / validation-split search, and serialized the winning model bundle with `pickle`.
4. **Scoring & Diagnostics (`scripts/07_model_evaluation.py`):** Generated classification reports, confusion matrices, multi-class One-vs-Rest (OvR) ROC curves, 500-resample bootstrap 95% confidence intervals, and slice-based error analysis.
5. **Deployment & Testing (`app.py`, `templates/`, `static/`, `scripts/08_test_api_client.py`, `postman/`):** Built a REST API (`GET /health`, `GET /api/metadata`, `GET /api/sample-test`, `POST /predict`, `POST /predict-batch`) and interactive web UI that displays both the top prediction and the full **9-class probability risk breakdown** alongside ground-truth validation on unseen held-out test cases.

**Technologies Used:** Python 3.13, `pandas`, `numpy`, `scikit-learn`, `imbalanced-learn`, `matplotlib`, `seaborn`, `pickle`, `Flask`, Jinja2, HTML5, CSS3, vanilla JavaScript (`Fetch API`), and Postman.

---

## 3. Data Exploration and Findings

### 3.1 Dataset Structure & Quality (`01_data_profiling.py`, `02_data_quality.py`, `03_data_preparation.py`)
- **Raw Records:** `41,542` rows × `31` columns (`0` exact duplicate rows).
- **Occurrence Deduplication:** `EVENT_UNIQUE_ID` has `32,797` distinct occurrences (`8,745` repeated rows reflect multiple victims or offences per incident). We created both `robbery_record_level.csv` (`41,542` rows) and `robbery_occurrence_level.csv` (`32,797` unique occurrences).
- **Missing Values:** Only `104` total missing cells in raw data (`LOCATION_TYPE`: 92 record-level / 66 occurrence-level; `OCC_YEAR`, `OCC_MONTH`, `OCC_DAY`, `OCC_DOY`, `OCC_DOW`, `PREMISES_TYPE`: 2 rows each).
- **Date & Coordinate Anomalies:** `0` invalid date strings and `0` report dates preceding occurrence dates. However, **1,123 records (`897` occurrences)** had `(0, 0)` coordinates and **1,170 records (`939` occurrences)** had `HOOD_158 = "NSA"` (Not Specified Area), which TPS documentation explains occurs when coordinates are outside Toronto or withheld for privacy.

### 3.2 Temporal & Geographic EDA Findings (`04_data_visualization.py`)
- **Annual Trend:** Occurrences peaked in **2017 (`3,214`)**, dipped during COVID-19 restrictions in **2021 (`1,802`)**, rebounded through **2024 (`2,518`)**, and totaled `2,011` in 2025 (`1,447` through Sept 30, 2026). *(See `outputs/figures/01_annual_robbery_trend.png`)*
- **Heatmap Proof of 2017 Peak vs. 2020–2021 Drop (`outputs/figures/16_2017_vs_2021_temporal_offence_heatmaps.png`):**
  - *Year × Month:* Monthly counts were normal through **March 2020 (`274`)**, plunged **40%** in **April 2020 (`165`)**, and reached a 12-year monthly low of **`96` in February 2021** during stay-at-home lockdowns.
  - *Year × Offence & Premises (2017 vs. 2021):* Street/pedestrian offences collapsed (`Outside` premises: `1,772 → 835`, `-52.9%`; `Mugging`: `1,012 → 413`, `-59.2%`; `Swarming`: `306 → 64`, `-79.1%`; `Financial Institute`: `122 → 40`, `-67.2%`; `Taxi`: `41 → 7`, `-82.9%`), whereas `Business` robberies barely changed (`405 → 380`, `-6.2%`) and `Vehicle Jacking` surged **`+80.0%`** (`50 → 90`).
- **Monthly, Weekday & Hourly Patterns:** Averages peak in **October (`234.25`)** and **November (`231.50`)** (`02_monthly_robbery_pattern.png`). **Friday (`5,077`)** and **Saturday (`4,810`)** record the highest weekday volumes (`03_weekday_robbery_pattern.png`), while hourly activity surges between **15:00 (`2,086`)** and **20:00–22:00** (peaking at **20:00 with `2,253`** and **21:00 with `2,226`**, `04_hourly_robbery_pattern.png`).
- **Geographic Concentration:** Top 10 neighbourhoods (led by **Moss Park (`1,167`)**, **Downtown Yonge East (`1,013`)**, and **West Humber-Clairville (`746`)**) account for **22.14%** of specified-neighbourhood occurrences; **Division D51 (`3,505`)** and **D43 (`2,672`)** lead police divisions (`06_top_10_neighbourhoods.png`, `07_robbery_by_police_division.png`).

### 3.3 Offence Occurrence Audit (Addressing Professor Feedback)
Per professor feedback (*"Check the highest occurrence per offence. It is not balanced, balance it"*), `05_data_modelling.py` audited all 14 `OFFENCE` classes (`outputs/tables/offence_occurrence_audit.csv`):

| Offence | Record-Level | Occurrence-Level | Share (%) | Action |
|---|---:|---:|---:|---|
| **Robbery - Mugging** *(Highest)* | 10,013 | **8,356** | **25.48%** | Kept |
| Robbery With Weapon | 8,317 | 6,261 | 19.09% | Kept |
| Robbery - Other | 7,121 | 5,850 | 17.84% | Kept |
| Robbery - Business | 6,183 | 4,657 | 14.20% | Kept |
| Robbery - Swarming | 2,947 | 2,256 | 6.88% | Kept |
| Robbery - Vehicle Jacking | 1,844 | 1,444 | 4.40% | Kept |
| Robbery - Purse Snatch | 1,284 | 1,166 | 3.56% | Kept |
| Robbery - Home Invasion | 1,914 | 1,137 | 3.47% | Kept |
| Robbery - Financial Institute | 1,098 | 932 | 2.84% | Kept |
| Robbery - Delivery Person | 338 | 324 | 0.99% | Merged (<500) |
| Robbery - Taxi | 282 | 260 | 0.79% | Merged (<500) |
| Robbery - Atm | 144 | 124 | 0.38% | Merged (<500) |
| Robbery - Armoured Car | 55 | 28 | 0.09% | Merged (<500) |
| **Robbery To Steal Firearm** *(Lowest)* | 2 | **2** | **0.01%** | Merged (<500) |

---

## 4. Feature Selection

### 4.1 Leakage Prevention & Column Screening
Out of `31` raw columns, we retained **12** occurrence-time and location predictors (plus `OCC_DATE` solely to recover the 2 missing date rows) and explicitly dropped:
- **Target Leakage:** `UCR_CODE` and `UCR_EXT` (`UCR_EXT` maps deterministically 1-to-1 to `OFFENCE`, e.g., `200` = Mugging, `110` = Financial Institute).
- **Post-Event Fields:** `REPORT_DATE`, `REPORT_YEAR`, `REPORT_MONTH`, `REPORT_DAY`, `REPORT_DOY`, `REPORT_DOW`, `REPORT_HOUR` (unavailable at occurrence time).
- **Identifiers & Constant:** `OBJECTID`, `EVENT_UNIQUE_ID`, `CSI_CATEGORY` (constant `"Robbery"`).
- **Redundant Columns:** Web Mercator `x`/`y` (duplicate `LAT_WGS84`/`LONG_WGS84`), `HOOD_158` (1-to-1 with `NEIGHBOURHOOD_158`), and deprecated `HOOD_140`/`NEIGHBOURHOOD_140`.

### 4.2 Feature Engineering & Ranking (`outputs/tables/feature_selection_scores.csv`)
From the 12 kept fields, we engineered **11 additional predictors** (`23` input features total):
- **Cyclical Encodings (6):** `HOUR_SIN`, `HOUR_COS`, `MONTH_SIN`, `MONTH_COS`, `DOY_SIN`, `DOY_COS`
- **Temporal Flags (2):** `IS_WEEKEND`, `TIME_OF_DAY` (`Late_Night`, `Morning`, `Afternoon`, `Evening`)
- **Missingness/Sentinel Indicators (3):** `IS_ZERO_COORDS`, `IS_NSA_HOOD`, `IS_MISSING_LOC_TYPE`

After one-hot encoding (`255` total columns), `ExtraTreesClassifier` importance + `mutual_info_classif` on `X_train_proc` selected **128 features** above the median threshold (`outputs/figures/09_feature_selection_importance.png`). The top predictors were:
1. `LOCATION_TYPE_Bank And Other Financial Institutions` (Importance `0.0591`, MI `0.1004`)
2. `OCC_YEAR` (`0.0402`)
3. `PREMISES_TYPE_Commercial` (`0.0354`, highest MI `0.2112`)
4. Spatial Coordinates `LAT_WGS84` (`0.0317`) and `LONG_WGS84` (`0.0309`)
5. Temporal/Cyclical features `OCC_DAY`, `DOY_COS`, `DOY_SIN`, `OCC_DOY`, `HOUR_COS`, `OCC_HOUR`, `HOUR_SIN` (`0.0263–0.0313`)
6. `PREMISES_TYPE_Outside` (`0.0238`, MI `0.1776`)

Comparing `All (255)` vs `Selected (128)` (`Random Forest (ROS, Selected 128)` got `Macro_F1 = 0.3711`, `BalAcc = 0.4886`), `HistGradientBoosting` performed best using all `255` encoded features (`Macro_F1 = 0.3989`) because gradient boosting naturally ignores low-signal sparse columns while preserving rare neighbourhood cues.

---

## 5. Data Modeling, Assumptions & Constraints

### 5.1 Cleaning & Wrangling Strategy
- **Whitespace & Missingness:** Stripped trailing spaces on `OCC_DOW`/`OCC_MONTH`, recovered 2 missing `OCC_*` rows from `OCC_DATE`, and labeled missing `LOCATION_TYPE` as `"Unknown"`.
- **Sentinel `(0, 0)` Coordinates:** Replaced `0.0` in `LAT_WGS84`/`LONG_WGS84` with `NaN` (preserving `IS_ZERO_COORDS = 1`) so `SimpleImputer(strategy="median")` + `StandardScaler()` fit strictly on Toronto coordinates rather than pulling the mean toward `(0, 0)`.
- **High-Cardinality Encoding:** Applied `OneHotEncoder(handle_unknown="ignore", min_frequency=15)` to `LOCATION_TYPE` and `NEIGHBOURHOOD_158` to avoid sparse overfitting.

### 5.2 Strict Split & Class Balancing (`outputs/figures/08_offence_class_imbalance_before_after.png`)
- **Strict Featurization Order:** Split `32,797` occurrences into **80% Train (`26,237`)** and **20% Test (`6,560`)** *before* fitting any imputer, scaler, encoder, selector, or resampler.
- **Training-Only Resampling:** Applied **SMOTE (`k_neighbors=5`)** and **RandomOverSampler** exclusively to `X_train_proc`, scaling all 9 classes from `[746..6,685]` up to **`6,685` samples each (`60,165` rows)** while keeping `X_test_proc` (`6,560` rows) untouched.

### 5.3 Key Assumptions & Constraints
1. **Occurrence-level deduplication:** Selecting one primary `OFFENCE` per `EVENT_UNIQUE_ID` simplifies multi-label incidents into single-label classification.
2. **Privacy-preserving open data:** TPS offsets coordinates to the nearest road intersection and omits suspect count, weapon indicators, and stolen property details.
3. **Rare-class consolidation (`< 500`):** Merging 5 classes (`0.01%–0.99%` share) assumes deployment focuses on the 9 major robbery patterns rather than 2-sample edge classes.

---

## 6. Model Building, Tuning & Evaluation Results

### 6.1 Model Comparison (`outputs/tables/model_comparison_scores.csv`, `outputs/figures/10_model_comparison_scores.png`)
We evaluated **17 configurations** across 5 algorithm families plus a naive baseline:

| Model | Balancing | Accuracy | Balanced Acc | Macro F1 | Weighted F1 | OvR ROC-AUC |
|---|---|---:|---:|---:|---:|---:|
| **HistGradientBoosting (SMOTE - Tuned)** | SMOTE (Tuned) | **0.4303** | 0.4299 | **0.3989** | **0.3967** | **0.8026** |
| Random Forest (SMOTE - Tuned) | SMOTE (Tuned) | 0.4259 | 0.4564 | 0.3953 | 0.3863 | 0.7973 |
| HistGradientBoosting (SMOTE) | SMOTE | 0.4297 | 0.4330 | 0.3946 | 0.3915 | 0.8026 |
| Decision Tree (SMOTE - Tuned) | SMOTE (Tuned) | 0.3913 | 0.4447 | 0.3818 | 0.3665 | 0.7643 |
| HistGradientBoosting (Class-Weighted) | Class Weight | 0.3700 | **0.4891** | 0.3780 | 0.3403 | 0.7998 |
| Logistic Regression (Unbalanced) | None | 0.4390 | 0.4180 | 0.3770 | 0.3842 | 0.8002 |
| Logistic Regression (SMOTE - Tuned) | SMOTE (Tuned) | 0.3338 | 0.4789 | 0.3518 | 0.2995 | 0.7868 |
| Decision Tree (Unbalanced) | None | 0.4180 | 0.3989 | 0.3708 | 0.3761 | 0.7615 |
| Dummy Baseline (Most Frequent) | None | 0.2547 | 0.1111 | 0.0451 | 0.1034 | 0.5000 |

### 6.2 Impact of Balancing & Hyperparameter Optimization (`06b_hyperparameter_tuning.py`)
- **Impact of Balancing (`unbalanced_vs_balanced_comparison.csv`):** Unbalanced Logistic Regression scored **`0.000` F1** on `Robbery - Purse Snatch` despite higher raw accuracy (`0.4390`). Balancing boosted **Balanced Accuracy** across every base algorithm (`+0.0651` class-weighted LogReg, `+0.0596` SMOTE LogReg, `+0.0489` class-weighted Decision Tree, `+0.0311` SMOTE Decision Tree) and restored minority-class recall (`14_per_class_f1_unbalanced_vs_balanced.png`).
- **Impact of Tuning (`tuning_before_vs_after.csv`, `15_hyperparameter_tuning_comparison.png`):** Leak-free `RandomizedSearchCV` / validation-split tuning improved Test `Macro_F1` for **all 4 SMOTE models**: Logistic Regression (`0.3496 → 0.3518`), Decision Tree (`0.3741 → 0.3818`), Random Forest (`0.3748 → 0.3953`, `+0.0205`), and HistGradientBoosting (`0.3946 → 0.3989`).

### 6.3 Per-Class Performance, Confusion Matrices & ROC (`outputs/figures/11`–`13`)
From `best_model_classification_report.csv` (`HistGradientBoosting (SMOTE - Tuned)`):

| Offence Class | Precision | Recall | F1-Score | Support | OvR ROC-AUC |
|---|---:|---:|---:|---:|---:|
| Robbery - Financial Institute | 0.7808 | **0.9194** | **0.8444** | 186 | **0.9909** |
| Robbery - Business | 0.5949 | **0.8745** | **0.7081** | 932 | **0.9514** |
| Robbery - Home Invasion | 0.3994 | 0.5482 | 0.4621 | 228 | **0.9639** |
| Robbery - Mugging | 0.4219 | 0.5835 | 0.4897 | 1,671 | 0.7414 |
| Robbery - Vehicle Jacking | 0.3345 | 0.3426 | 0.3385 | 289 | **0.8804** |
| Robbery - Other | 0.3337 | 0.2534 | 0.2881 | 1,318 | 0.6563 |
| Robbery With Weapon | 0.3086 | 0.1957 | 0.2395 | 1,252 | 0.6388 |
| Robbery - Swarming | 0.2500 | 0.1086 | 0.1515 | 451 | 0.7181 |
| Robbery - Purse Snatch | 0.1667 | 0.0429 | 0.0683 | 233 | 0.6825 |

---

## 7. Challenges & Detailed Reasons for ~43% Top-1 Accuracy

A central analytical finding of this project is **why Top-1 accuracy across 9 classes is `43.03%` while Top-3 accuracy reaches `80.50%` and Macro ROC-AUC reaches `0.8026`**:

1. **Missing Behavioral & Incident Features (Privacy Limits in TPS Open Data):**
   The dataset only exposes **when** (`OCC_*` date/hour) and **approximately where** (`PREMISES_TYPE`, `LOCATION_TYPE`, `NEIGHBOURHOOD_158`, intersection coordinates). It intentionally excludes **weapon type**, **suspect count** (solo vs group), **property targeted** (cash vs purse vs vehicle), and **victim/incident narratives**. Without those fields, a street robbery at night looks nearly identical whether it is a `Mugging`, `Swarming`, `Purse Snatch`, or `With Weapon`.
2. **Severe Class Overlap in the `Outside` Premises Slice (`51.2%` of Test Data):**
   Slice-based error analysis (`outputs/tables/slice_error_analysis.csv`) shows **`Commercial` premises achieve `55.25%` accuracy** (and Financial Institutes reach `91.9%` recall / `0.9909` AUC), whereas **`Outside` occurrences (`3,356 / 6,560` rows) drop to `37.78%` accuracy** and **`Apartment` drops to `32.63%`**. The detailed confusion matrix (`12_best_model_confusion_matrix_detailed.png`) confirms that **50.6%** of `Purse Snatch`, **46.8%** of `Swarming`, and **33.5%** of `With Weapon` are predicted as `Mugging` because they share identical street/hour distributions.
3. **Multi-Offence Event Ambiguity (`2,648` Occurrences):**
   `03_data_preparation.py` revealed **2,648 distinct `EVENT_UNIQUE_ID` incidents** tagged with more than one `OFFENCE` in the raw log (e.g., an occurrence recorded as both *Robbery With Weapon* and *Robbery - Mugging*). Deduplicating to one label per event creates an irreducible Bayes-error ceiling.
4. **9-Class Complexity vs. Binary Tasks:**
   Unlike a 2-class problem (50% random baseline), 9-class random guessing yields **11.11%** and the majority baseline (`DummyClassifier`) yields **25.47%**. Reaching **43.03%** Top-1 and **80.50%** Top-3 represents substantial predictive lift (**+17.56 pts** above majority baseline).
5. **Intentional SMOTE Balancing Trade-Off & Coordinate Snapping:**
   SMOTE prevents the model from defaulting solely to `Mugging`/`Other`, trading a few points of raw accuracy for substantially higher Balanced Accuracy (`0.4299` vs `0.1111`) and Macro-F1 (`0.3989` vs `0.0451`). Additionally, TPS snaps coordinates to the nearest road intersection rather than exact premises addresses.
6. **Engineering & Compute Challenges Solved:**
   - **Windows OpenBLAS Thread Deadlock:** Solved multi-threaded BLAS hangs during `LogisticRegression` fitting by setting `OPENBLAS_NUM_THREADS=1` and `MKL_NUM_THREADS=1` while preserving OpenMP speed for `HistGradientBoosting`.
   - **SMOTE Overfitting Risk:** Mitigated synthetic memorization using `l2_regularization=5.0`, `min_samples_leaf=40`, `learning_rate=0.05`, and `early_stopping=True`.

---

## 8. Deployment & Verification (`app.py`, `08_test_api_client.py`)

- **Model Serialization:** `HistGradientBoosting (SMOTE - Tuned)`, its fitted `ColumnTransformer`, and `LabelEncoder` are serialized together in `models/best_robbery_model.pkl` via `pickle`.
- **Flask REST API & Frontend:** `app.py` serves `templates/index.html` at `http://127.0.0.1:5000` and exposes `/health`, `/api/metadata`, `/api/sample-test`, `/predict`, and `/predict-batch`. Because Top-3 accuracy is **80.50%**, the UI presents both the **Primary Predicted Offence** and the **Top-3 & Full 9-Class Probability Breakdown**, plus a copyable **Postman JSON Request Preview**.
- **Automated Test Results (`08_test_api_client.py`):** Verified all endpoints live over HTTP, confirmed `HTTP 400` validation on malformed inputs, and scored **200 unseen held-out test records** via `/predict-batch` (**Top-1: `43.50%`**, **Top-3: `80.50%`**).
