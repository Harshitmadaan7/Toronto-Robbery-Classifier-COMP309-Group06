# Toronto Robbery Offence Classifier — COMP309 Group 06

End-to-end machine learning pipeline, class-imbalance study, and Flask REST API + interactive web client built on **Toronto Police Service (TPS) Robbery Open Data** (`Robbery_Open_Data.csv`).

---

## Project Architecture

```text
Data Exploration_Group06/
├── app.py                                      # Flask REST API + Jinja2 web app
├── requirements.txt                            # Pinned Python dependencies
├── REPORT.md                                   # Full COMP309 project report (incl. challenges & accuracy analysis)
├── data/
│   ├── Robbery_Open_Data.csv                   # Raw TPS Robbery Open Data (41,542 records)
│   └── processed/                              # Record-level & occurrence-level CSVs (32,797 occurrences)
├── deliverables/
│   ├── COMP309_Group06_Toronto_Robbery_Presentation.pptx  # 13-slide Week 14 presentation deck
│   └── COMP309_Group06_Toronto_Robbery_Report.docx        # Formatted Word technical report
├── documentation/
│   └── PSDP_Open_Data_Documentation.pdf        # Official TPS Open Data metadata guide
├── models/
│   ├── best_robbery_model.pkl                  # Serialized HistGradientBoosting (SMOTE - Tuned) bundle
│   ├── test_samples.pkl                        # Held-out 6,560 unseen test occurrences for live API/UI demos
│   └── api_metadata.json                       # Valid categories, neighbourhood centroids & lookup maps
├── outputs/
│   ├── figures/                                # EDA, imbalance, feature selection, CM, ROC & tuning charts (01–15)
│   └── tables/                                 # Profiling, quality, model scores, CV, CIs & slice error CSVs
├── postman/
│   └── Toronto_Robbery_API.postman_collection.json
├── scripts/
│   ├── 01_data_profiling.py                    # Profiling & descriptive statistics
│   ├── 02_data_quality.py                      # Missing values, duplicates & geo validation
│   ├── 03_data_preparation.py                  # Record-level & occurrence-level preparation
│   ├── 04_data_visualization.py                # Temporal & geographic EDA visualizations
│   ├── 05_data_modelling.py                   # Offence audit, leak-free engineering, split & SMOTE balancing
│   ├── 06_model_building.py                    # 13 model configurations + 5-fold stratified CV + pickle export
│   ├── 06b_hyperparameter_tuning.py            # RandomizedSearchCV & validation-split hyperparameter optimization
│   ├── 07_model_evaluation.py                  # Confusion matrices, OvR ROC curves, bootstrap CIs & slice analysis
│   ├── 08_test_api_client.py                   # Automated API client testing on unseen held-out test records
│   ├── 09_generate_presentation.py             # Generates COMP309_Group06_Toronto_Robbery_Presentation.pptx
│   ├── 10_generate_word_report.py              # Generates COMP309_Group06_Toronto_Robbery_Report.docx
│   └── feature_utils.py                        # Shared payload validation & feature engineering module
├── static/
│   ├── app.js                                  # Accessible form validation, fetch inference & Postman preview
│   └── styles.css                              # Adaptive light/dark theme & responsive layout
└── templates/
    └── index.html                              # Interactive Jinja2 frontend UI
```

---

## Setup & Execution

### 1. Environment Setup
```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

### 2. Full Pipeline Execution Order
```powershell
.venv\Scripts\python.exe scripts\01_data_profiling.py
.venv\Scripts\python.exe scripts\02_data_quality.py
.venv\Scripts\python.exe scripts\03_data_preparation.py
.venv\Scripts\python.exe scripts\04_data_visualization.py
.venv\Scripts\python.exe scripts\05_data_modelling.py
.venv\Scripts\python.exe scripts\06_model_building.py
.venv\Scripts\python.exe scripts\06b_hyperparameter_tuning.py
.venv\Scripts\python.exe scripts\07_model_evaluation.py
```

### 3. Run the Flask API & Web UI
```powershell
.venv\Scripts\python.exe app.py
```
Open **http://127.0.0.1:5000** in your browser or import `postman/Toronto_Robbery_API.postman_collection.json` into Postman.

### 4. Run Automated API Tests (Unseen Test Set)
```powershell
.venv\Scripts\python.exe scripts\08_test_api_client.py
```

---

## Key Results Summary (`HistGradientBoosting (SMOTE - Tuned)`)
- **Dataset:** 32,797 unique robbery occurrences consolidated into **9 classes** (merging 5 rare `< 500` classes into `Robbery - Other`).
- **Class Balancing:** Training split (`26,237` rows) balanced via **SMOTE** to `6,685` samples per class (`60,165` total), while the `6,560`-row test set remained untouched.
- **Held-Out Test Metrics:**
  - **Accuracy:** `43.03%` (95% CI: `[41.88%, 44.11%]` vs `25.47%` majority baseline / `11.11%` random chance)
  - **Top-3 Accuracy (200-sample API batch):** `80.50%` (`161/200`)
  - **Macro F1-Score:** `0.3989` (95% CI: `[0.3863, 0.4108]`)
  - **Weighted F1-Score:** `0.3967`
  - **Macro OvR ROC-AUC:** `0.8026` (`0.9909` on Financial Institute, `0.9639` on Home Invasion, `0.9514` on Business)

See [REPORT.md](REPORT.md) for the complete project write-up, assumptions, challenges, and accuracy analysis.
