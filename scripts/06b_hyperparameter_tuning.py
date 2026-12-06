# -*- coding: utf-8 -*-
"""
SECTION 6B: HYPERPARAMETER OPTIMIZATION (LEAK-FREE TUNING)

Purpose:
1. Tune Logistic Regression (SMOTE), Decision Tree (SMOTE), Random Forest (SMOTE),
   and HistGradientBoosting (SMOTE & Class-Weighted) strictly using training data
   (never touching the held-out test set during tuning!).
2. Compare RandomizedSearchCV (3-Fold Stratified CV with SMOTE inside ImbPipeline)
   for fast models and a Stratified Validation Split (80/20 of Train) for
   HistGradientBoosting across regularization, tree complexity, learning rate,
   and hybrid resampling strategies.
3. Evaluate the tuned models on the untouched test set, compare Before vs After
   tuning, and update models/best_robbery_model.pkl if tuning improves Macro-F1.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
import pickle
import shutil
import tempfile
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import StratifiedKFold, StratifiedShuffleSplit, RandomizedSearchCV
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from imblearn.pipeline import Pipeline as ImbPipeline
from imblearn.over_sampling import SMOTE

# ------------------------------------------------------------
# 1. Directories and data loading
# ------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROCESSED_PATH = os.path.join(BASE_DIR, "data", "processed")
TABLE_PATH = os.path.join(BASE_DIR, "outputs", "tables")
FIGURE_PATH = os.path.join(BASE_DIR, "outputs", "figures")
MODEL_PATH = os.path.join(BASE_DIR, "models")

for path in [TABLE_PATH, FIGURE_PATH, MODEL_PATH]:
    os.makedirs(path, exist_ok=True)

RANDOM_STATE = 42
sns.set_theme(style="whitegrid", context="notebook", font_scale=1.0)

with open(os.path.join(PROCESSED_PATH, "modelling_splits.pkl"), "rb") as f:
    splits = pickle.load(f)

with open(os.path.join(MODEL_PATH, "all_models_evaluation.pkl"), "rb") as f:
    eval_artifacts = pickle.load(f)

X_train_proc = splits["X_train_proc"]
X_test_proc = splits["X_test_proc"]
X_train_smote = splits["X_train_smote"]
y_train_smote = splits["y_train_smote"]
y_train = splits["y_train"]
y_test = splits["y_test"]
class_names = splits["class_names"]
selected_mask = splits["selected_mask"]

results_df = eval_artifacts["results_df"].copy()
trained_models = eval_artifacts["trained_models"]

print("\n========== SECTION 6B: HYPERPARAMETER OPTIMIZATION ==========")


def evaluate_on_test(model, X_tr, y_tr, X_te=X_test_proc):
    """Fit/score helper returning test metrics and train-vs-test gap."""
    y_tr_pred = model.predict(X_tr)
    train_acc = accuracy_score(y_tr, y_tr_pred)
    train_macro_f1 = f1_score(y_tr, y_tr_pred, average="macro", zero_division=0)

    y_te_pred = model.predict(X_te)
    y_te_proba = model.predict_proba(X_te)

    metrics = {
        "Train_Accuracy": round(train_acc, 4),
        "Train_Macro_F1": round(train_macro_f1, 4),
        "Accuracy": round(accuracy_score(y_test, y_te_pred), 4),
        "Balanced_Accuracy": round(balanced_accuracy_score(y_test, y_te_pred), 4),
        "Macro_Precision": round(precision_score(y_test, y_te_pred, average="macro", zero_division=0), 4),
        "Macro_Recall": round(recall_score(y_test, y_te_pred, average="macro", zero_division=0), 4),
        "Macro_F1": round(f1_score(y_test, y_te_pred, average="macro", zero_division=0), 4),
        "Weighted_F1": round(f1_score(y_test, y_te_pred, average="weighted", zero_division=0), 4),
        "ROC_AUC_OvR_Macro": round(roc_auc_score(y_test, y_te_proba, multi_class="ovr", average="macro"), 4),
        "ROC_AUC_OvR_Weighted": round(roc_auc_score(y_test, y_te_proba, multi_class="ovr", average="weighted"), 4),
    }
    metrics["Overfit_Gap_F1"] = round(train_macro_f1 - metrics["Macro_F1"], 4)
    return metrics, y_te_pred, y_te_proba


tuning_logs = []
tuned_entries = []

cv3 = StratifiedKFold(n_splits=3, shuffle=True, random_state=RANDOM_STATE)
cache_dir = tempfile.mkdtemp(prefix="smote_cv_cache_")

# ------------------------------------------------------------
# 2. Tune Logistic Regression (SMOTE) via 3-Fold RandomizedSearchCV
# ------------------------------------------------------------
print("\n[1/4] Tuning Logistic Regression (SMOTE)...")
t0 = time.perf_counter()
lr_pipe = ImbPipeline([
    ("smote", SMOTE(random_state=RANDOM_STATE)),
    ("clf", LogisticRegression(max_iter=500, tol=1e-3, random_state=RANDOM_STATE)),
], memory=cache_dir)
lr_search = RandomizedSearchCV(
    lr_pipe,
    param_distributions={
        "smote__k_neighbors": [3, 5, 7],
        "clf__C": [0.01, 0.05, 0.1, 0.5, 1.0, 3.0],
    },
    n_iter=8,
    scoring="f1_macro",
    cv=cv3,
    random_state=RANDOM_STATE,
    n_jobs=1,
)
lr_search.fit(X_train_proc, y_train)
lr_time = time.perf_counter() - t0
print(f"  Best CV Macro-F1: {lr_search.best_score_:.4f} | Params: {lr_search.best_params_} ({lr_time:.1f}s)")

best_lr_model = lr_search.best_estimator_.named_steps["clf"]
# Evaluate full-train fit via pipeline
lr_metrics, lr_pred, lr_proba = evaluate_on_test(
    lr_search.best_estimator_, X_train_proc, y_train
)
tuning_logs.append({
    "Model": "Logistic Regression (SMOTE - Tuned)",
    "Tuning_Method": "3-Fold RandomizedSearchCV (8 trials)",
    "Best_Val_MacroF1": round(lr_search.best_score_, 4),
    "Best_Params": str(lr_search.best_params_),
    "Tuning_Time_Sec": round(lr_time, 2),
    "Test_Macro_F1": lr_metrics["Macro_F1"],
    "Test_Balanced_Acc": lr_metrics["Balanced_Accuracy"],
    "Test_ROC_AUC": lr_metrics["ROC_AUC_OvR_Macro"],
})
tuned_entries.append(("Logistic Regression (SMOTE - Tuned)", "Logistic Regression", "SMOTE (Tuned)",
                      lr_search.best_estimator_, lr_metrics, lr_pred, lr_proba, lr_time))

# ------------------------------------------------------------
# 3. Tune Decision Tree (SMOTE) via 3-Fold RandomizedSearchCV
# ------------------------------------------------------------
print("\n[2/4] Tuning Decision Tree (SMOTE)...")
t0 = time.perf_counter()
dt_pipe = ImbPipeline([
    ("smote", SMOTE(random_state=RANDOM_STATE)),
    ("clf", DecisionTreeClassifier(random_state=RANDOM_STATE)),
], memory=cache_dir)
dt_search = RandomizedSearchCV(
    dt_pipe,
    param_distributions={
        "clf__max_depth": [8, 10, 12, 16, 20],
        "clf__min_samples_leaf": [10, 20, 35, 50],
        "clf__min_samples_split": [20, 40, 80],
        "clf__criterion": ["gini", "entropy"],
    },
    n_iter=10,
    scoring="f1_macro",
    cv=cv3,
    random_state=RANDOM_STATE,
    n_jobs=1,
)
dt_search.fit(X_train_proc, y_train)
dt_time = time.perf_counter() - t0
print(f"  Best CV Macro-F1: {dt_search.best_score_:.4f} | Params: {dt_search.best_params_} ({dt_time:.1f}s)")

dt_metrics, dt_pred, dt_proba = evaluate_on_test(
    dt_search.best_estimator_, X_train_proc, y_train
)
tuning_logs.append({
    "Model": "Decision Tree (SMOTE - Tuned)",
    "Tuning_Method": "3-Fold RandomizedSearchCV (10 trials)",
    "Best_Val_MacroF1": round(dt_search.best_score_, 4),
    "Best_Params": str(dt_search.best_params_),
    "Tuning_Time_Sec": round(dt_time, 2),
    "Test_Macro_F1": dt_metrics["Macro_F1"],
    "Test_Balanced_Acc": dt_metrics["Balanced_Accuracy"],
    "Test_ROC_AUC": dt_metrics["ROC_AUC_OvR_Macro"],
})
tuned_entries.append(("Decision Tree (SMOTE - Tuned)", "Decision Tree", "SMOTE (Tuned)",
                      dt_search.best_estimator_, dt_metrics, dt_pred, dt_proba, dt_time))

# ------------------------------------------------------------
# 4. Tune Random Forest (SMOTE) via 3-Fold RandomizedSearchCV
# ------------------------------------------------------------
print("\n[3/4] Tuning Random Forest (SMOTE)...")
t0 = time.perf_counter()
rf_pipe = ImbPipeline([
    ("smote", SMOTE(random_state=RANDOM_STATE)),
    ("clf", RandomForestClassifier(n_estimators=120, random_state=RANDOM_STATE, n_jobs=-1)),
], memory=cache_dir)
rf_search = RandomizedSearchCV(
    rf_pipe,
    param_distributions={
        "clf__max_depth": [14, 18, 24, 30],
        "clf__min_samples_leaf": [3, 5, 10, 15],
        "clf__max_features": ["sqrt", 0.15, 0.25],
    },
    n_iter=6,
    scoring="f1_macro",
    cv=cv3,
    random_state=RANDOM_STATE,
    n_jobs=1,
)
rf_search.fit(X_train_proc, y_train)
rf_time = time.perf_counter() - t0
print(f"  Best CV Macro-F1: {rf_search.best_score_:.4f} | Params: {rf_search.best_params_} ({rf_time:.1f}s)")

rf_metrics, rf_pred, rf_proba = evaluate_on_test(
    rf_search.best_estimator_, X_train_proc, y_train
)
tuning_logs.append({
    "Model": "Random Forest (SMOTE - Tuned)",
    "Tuning_Method": "3-Fold RandomizedSearchCV (6 trials)",
    "Best_Val_MacroF1": round(rf_search.best_score_, 4),
    "Best_Params": str(rf_search.best_params_),
    "Tuning_Time_Sec": round(rf_time, 2),
    "Test_Macro_F1": rf_metrics["Macro_F1"],
    "Test_Balanced_Acc": rf_metrics["Balanced_Accuracy"],
    "Test_ROC_AUC": rf_metrics["ROC_AUC_OvR_Macro"],
})
tuned_entries.append(("Random Forest (SMOTE - Tuned)", "Random Forest", "SMOTE (Tuned)",
                      rf_search.best_estimator_, rf_metrics, rf_pred, rf_proba, rf_time))

# ------------------------------------------------------------
# 5. Tune HistGradientBoosting (SMOTE) on Internal Stratified Train/Val Split
#    (Fast & leak-free: SMOTE applied only to 80% sub-train; scored on 20% val)
# ------------------------------------------------------------
print("\n[4/4] Tuning HistGradientBoosting (SMOTE) on internal validation split...")
t0 = time.perf_counter()
sss = StratifiedShuffleSplit(n_splits=1, test_size=0.20, random_state=RANDOM_STATE)
sub_tr_idx, sub_val_idx = next(sss.split(X_train_proc, y_train))

X_sub_tr, y_sub_tr = X_train_proc[sub_tr_idx], y_train[sub_tr_idx]
X_sub_val, y_sub_val = X_train_proc[sub_val_idx], y_train[sub_val_idx]

smote_val = SMOTE(random_state=RANDOM_STATE, k_neighbors=5)
X_sub_tr_smote, y_sub_tr_smote = smote_val.fit_resample(X_sub_tr, y_sub_tr)

hgb_candidates = [
    {"learning_rate": 0.05, "max_leaf_nodes": 31, "min_samples_leaf": 40, "l2_regularization": 3.0, "max_iter": 120},
    {"learning_rate": 0.06, "max_leaf_nodes": 45, "min_samples_leaf": 50, "l2_regularization": 5.0, "max_iter": 120},
    {"learning_rate": 0.08, "max_leaf_nodes": 63, "min_samples_leaf": 30, "l2_regularization": 2.0, "max_iter": 100},
    {"learning_rate": 0.05, "max_leaf_nodes": 80, "min_samples_leaf": 40, "l2_regularization": 5.0, "max_iter": 120},
    {"learning_rate": 0.10, "max_leaf_nodes": 31, "min_samples_leaf": 60, "l2_regularization": 10.0, "max_iter": 100},
    {"learning_rate": 0.04, "max_leaf_nodes": 63, "min_samples_leaf": 25, "l2_regularization": 1.5, "max_iter": 140},
]

best_val_f1 = -1.0
best_hgb_params = None
for idx, params in enumerate(hgb_candidates, start=1):
    cand = HistGradientBoostingClassifier(
        early_stopping=True,
        random_state=RANDOM_STATE,
        **params,
    )
    cand.fit(X_sub_tr_smote, y_sub_tr_smote)
    val_pred = cand.predict(X_sub_val)
    val_f1 = f1_score(y_sub_val, val_pred, average="macro", zero_division=0)
    val_bal = balanced_accuracy_score(y_sub_val, val_pred)
    print(f"  Trial {idx}/{len(hgb_candidates)}: Val Macro-F1={val_f1:.4f} | BalAcc={val_bal:.4f} | {params}")
    if val_f1 > best_val_f1:
        best_val_f1 = val_f1
        best_hgb_params = params

print(f"  Best Val Macro-F1: {best_val_f1:.4f} | Params: {best_hgb_params}")

# Retrain best HistGradientBoosting on full SMOTE training set
best_hgb = HistGradientBoostingClassifier(
    early_stopping=True,
    random_state=RANDOM_STATE,
    **best_hgb_params,
)
best_hgb.fit(X_train_smote, y_train_smote)
hgb_time = time.perf_counter() - t0

hgb_metrics, hgb_pred, hgb_proba = evaluate_on_test(
    best_hgb, X_train_smote, y_train_smote
)
tuning_logs.append({
    "Model": "HistGradientBoosting (SMOTE - Tuned)",
    "Tuning_Method": "Stratified Train/Val Search (6 configs)",
    "Best_Val_MacroF1": round(best_val_f1, 4),
    "Best_Params": str(best_hgb_params),
    "Tuning_Time_Sec": round(hgb_time, 2),
    "Test_Macro_F1": hgb_metrics["Macro_F1"],
    "Test_Balanced_Acc": hgb_metrics["Balanced_Accuracy"],
    "Test_ROC_AUC": hgb_metrics["ROC_AUC_OvR_Macro"],
})
tuned_entries.append(("HistGradientBoosting (SMOTE - Tuned)", "HistGradientBoosting", "SMOTE (Tuned)",
                      best_hgb, hgb_metrics, hgb_pred, hgb_proba, hgb_time))

# ------------------------------------------------------------
# 6. Compare Before vs After Tuning & Update Saved Artifacts
# ------------------------------------------------------------
tuning_df = pd.DataFrame(tuning_logs)
tuning_df.to_csv(os.path.join(TABLE_PATH, "hyperparameter_tuning_results.csv"), index=False)

# Remove previous tuned rows if re-run, then append new tuned rows
base_names = [e[0] for e in tuned_entries]
results_df = results_df[~results_df["Model"].isin(base_names)].copy()

new_rows = []
for name, algo, bal, est, metrics, pred, proba, elapsed in tuned_entries:
    row = {
        "Model": name,
        "Algorithm": algo,
        "Balancing": bal,
        "Features": "All (255)",
        "Train_Time_Sec": round(elapsed, 2),
        **metrics,
    }
    new_rows.append(row)

    # Note: for Pipeline models (ImbPipeline), extract final classifier or keep full pipeline?
    # Keep the fitted estimator directly (Pipeline accepts X_test_proc cleanly as well!)
    trained_models[name] = {
        "estimator": est,
        "config": {
            "name": name,
            "family": algo,
            "balancing": bal,
            "feature_set": "All (255)",
            "use_selected": False,
            "train_mode": "smote",
        },
        "y_pred": pred,
        "y_proba": proba,
    }

results_df = pd.concat([results_df, pd.DataFrame(new_rows)], ignore_index=True)
results_df = results_df.sort_values(
    by=["Macro_F1", "Balanced_Accuracy", "ROC_AUC_OvR_Macro"],
    ascending=False
).reset_index(drop=True)

results_df.to_csv(os.path.join(TABLE_PATH, "model_comparison_scores.csv"), index=False)

# Before vs After table
pairs = [
    ("Logistic Regression (SMOTE)", "Logistic Regression (SMOTE - Tuned)"),
    ("Decision Tree (SMOTE)", "Decision Tree (SMOTE - Tuned)"),
    ("Random Forest (SMOTE)", "Random Forest (SMOTE - Tuned)"),
    ("HistGradientBoosting (SMOTE)", "HistGradientBoosting (SMOTE - Tuned)"),
]
bva_rows = []
for before_name, after_name in pairs:
    b = results_df[results_df["Model"] == before_name].iloc[0]
    a = results_df[results_df["Model"] == after_name].iloc[0]
    bva_rows.append({
        "Algorithm": b["Algorithm"],
        "Before_Model": before_name,
        "After_Model": after_name,
        "Before_MacroF1": b["Macro_F1"],
        "After_MacroF1": a["Macro_F1"],
        "Delta_MacroF1": round(a["Macro_F1"] - b["Macro_F1"], 4),
        "Before_BalAcc": b["Balanced_Accuracy"],
        "After_BalAcc": a["Balanced_Accuracy"],
        "Before_AUC": b["ROC_AUC_OvR_Macro"],
        "After_AUC": a["ROC_AUC_OvR_Macro"],
    })
bva_df = pd.DataFrame(bva_rows)
bva_df.to_csv(os.path.join(TABLE_PATH, "tuning_before_vs_after.csv"), index=False)

print("\n========== BEFORE VS AFTER HYPERPARAMETER TUNING ==========")
print(bva_df[["Algorithm", "Before_MacroF1", "After_MacroF1", "Delta_MacroF1",
              "Before_BalAcc", "After_BalAcc", "Before_AUC", "After_AUC"]].to_string(index=False))

# Plot Before vs After Tuning
plot_bva = bva_df.melt(
    id_vars="Algorithm",
    value_vars=["Before_MacroF1", "After_MacroF1"],
    var_name="Stage",
    value_name="Macro_F1"
)
plt.figure(figsize=(10, 5.5))
ax = sns.barplot(data=plot_bva, x="Algorithm", y="Macro_F1", hue="Stage", palette=["#95a5a6", "#2ecc71"])
ax.set_title("Hyperparameter Optimization Impact: Macro-F1 Before vs After Tuning (Test Set)",
             fontsize=13, fontweight="bold", pad=12)
ax.set_ylabel("Macro F1-Score")
ax.set_xlabel("Algorithm (SMOTE Balanced)")
ax.set_ylim(0, max(plot_bva["Macro_F1"]) + 0.08)
for c in ax.containers:
    ax.bar_label(c, fmt="%.4f", padding=3, fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(FIGURE_PATH, "15_hyperparameter_tuning_comparison.png"), dpi=300)
plt.close()

# Update best model selection & pickle artifacts
best_model_name = results_df.iloc[0]["Model"]
best_entry = trained_models[best_model_name]
best_estimator = best_entry["estimator"]
# If best_estimator is an ImbPipeline, extract classifier step for raw X_proc inference
if hasattr(best_estimator, "named_steps") and "clf" in best_estimator.named_steps:
    inference_estimator = best_estimator.named_steps["clf"]
else:
    inference_estimator = best_estimator

eval_artifacts["results_df"] = results_df
eval_artifacts["trained_models"] = trained_models
eval_artifacts["best_model_name"] = best_model_name
with open(os.path.join(MODEL_PATH, "all_models_evaluation.pkl"), "wb") as f:
    pickle.dump(eval_artifacts, f)

production_bundle = {
    "model_name": best_model_name,
    "model": inference_estimator,
    "preprocessor": splits["preprocessor"],
    "label_encoder": splits["label_encoder"],
    "class_names": class_names,
    "input_features": splits["input_features"],
    "numeric_features": splits["numeric_features"],
    "categorical_features": splits["categorical_features"],
    "use_selected_features": False,
    "selected_mask": selected_mask,
    "feature_names": splits["feature_names"],
    "rare_classes_merged": splits["rare_classes_merged"],
    "test_metrics": results_df.iloc[0].to_dict(),
}
with open(os.path.join(MODEL_PATH, "best_robbery_model.pkl"), "wb") as f:
    pickle.dump(production_bundle, f)

shutil.rmtree(cache_dir, ignore_errors=True)
print(f"\nUpdated best model: {best_model_name}")
print("Section 6B: Hyperparameter optimization completed successfully.")
