# -*- coding: utf-8 -*-
"""
SECTION 6: PREDICTIVE MODEL BUILDING & SERIALIZATION

Purpose:
1. Load the leak-free train/test splits and balanced training datasets from Section 5.
2. Establish a naive baseline (DummyClassifier) and compare multiple classification
   algorithms (Logistic Regression, Decision Tree, Random Forest, Extra Trees,
   and HistGradientBoosting) across:
     - Unbalanced training data
     - Class-weighted training data
     - SMOTE-balanced training data
     - RandomOverSampler-balanced training data
     - Full (255) vs Selected (128) feature subsets
3. Check overfitting by comparing Train vs 5-Fold Stratified CV vs Test scores.
4. Select the best performing model based on Test Macro-F1 / Balanced Accuracy /
   ROC-AUC and serialize the complete inference package using pickle.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
import pickle
import numpy as np
import pandas as pd

from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import (
    RandomForestClassifier,
    ExtraTreesClassifier,
    HistGradientBoostingClassifier,
)
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from imblearn.pipeline import Pipeline as ImbPipeline
from imblearn.over_sampling import SMOTE, RandomOverSampler

# ------------------------------------------------------------
# 1. Directories and data loading
# ------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROCESSED_PATH = os.path.join(BASE_DIR, "data", "processed")
TABLE_PATH = os.path.join(BASE_DIR, "outputs", "tables")
MODEL_PATH = os.path.join(BASE_DIR, "models")

os.makedirs(TABLE_PATH, exist_ok=True)
os.makedirs(MODEL_PATH, exist_ok=True)

RANDOM_STATE = 42

with open(os.path.join(PROCESSED_PATH, "modelling_splits.pkl"), "rb") as f:
    bundle = pickle.load(f)

X_train_proc = bundle["X_train_proc"]
X_test_proc = bundle["X_test_proc"]
X_train_smote = bundle["X_train_smote"]
y_train_smote = bundle["y_train_smote"]
X_train_ros = bundle["X_train_ros"]
y_train_ros = bundle["y_train_ros"]
y_train = bundle["y_train"]
y_test = bundle["y_test"]
selected_mask = bundle["selected_mask"]
class_names = bundle["class_names"]

print("\n========== SECTION 6: PREDICTIVE MODEL BUILDING ==========")
print(f"Train (imbalanced): {X_train_proc.shape}, Train (SMOTE): {X_train_smote.shape}")
print(f"Test (untouched):   {X_test_proc.shape}, Classes: {len(class_names)}")

# ------------------------------------------------------------
# 2. Define model experiments
# ------------------------------------------------------------
experiments = [
    {
        "name": "Dummy Baseline (Most Frequent)",
        "family": "Baseline",
        "balancing": "None",
        "feature_set": "All (255)",
        "use_selected": False,
        "train_mode": "unbalanced",
        "estimator": DummyClassifier(strategy="most_frequent"),
    },
    {
        "name": "Logistic Regression (Unbalanced)",
        "family": "Logistic Regression",
        "balancing": "None",
        "feature_set": "All (255)",
        "use_selected": False,
        "train_mode": "unbalanced",
        "estimator": LogisticRegression(
            C=1.0, max_iter=500, tol=1e-3, random_state=RANDOM_STATE
        ),
    },
    {
        "name": "Logistic Regression (Class-Weighted)",
        "family": "Logistic Regression",
        "balancing": "Class Weight",
        "feature_set": "All (255)",
        "use_selected": False,
        "train_mode": "unbalanced",
        "estimator": LogisticRegression(
            C=1.0, max_iter=500, tol=1e-3, class_weight="balanced", random_state=RANDOM_STATE
        ),
    },
    {
        "name": "Logistic Regression (SMOTE)",
        "family": "Logistic Regression",
        "balancing": "SMOTE",
        "feature_set": "All (255)",
        "use_selected": False,
        "train_mode": "smote",
        "estimator": LogisticRegression(
            C=1.0, max_iter=500, tol=1e-3, random_state=RANDOM_STATE
        ),
    },
    {
        "name": "Decision Tree (Unbalanced)",
        "family": "Decision Tree",
        "balancing": "None",
        "feature_set": "All (255)",
        "use_selected": False,
        "train_mode": "unbalanced",
        "estimator": DecisionTreeClassifier(
            max_depth=14, min_samples_leaf=15, random_state=RANDOM_STATE
        ),
    },
    {
        "name": "Decision Tree (Class-Weighted)",
        "family": "Decision Tree",
        "balancing": "Class Weight",
        "feature_set": "All (255)",
        "use_selected": False,
        "train_mode": "unbalanced",
        "estimator": DecisionTreeClassifier(
            max_depth=14, min_samples_leaf=15,
            class_weight="balanced", random_state=RANDOM_STATE
        ),
    },
    {
        "name": "Decision Tree (SMOTE)",
        "family": "Decision Tree",
        "balancing": "SMOTE",
        "feature_set": "All (255)",
        "use_selected": False,
        "train_mode": "smote",
        "estimator": DecisionTreeClassifier(
            max_depth=14, min_samples_leaf=15, random_state=RANDOM_STATE
        ),
    },
    {
        "name": "Random Forest (Class-Weighted)",
        "family": "Random Forest",
        "balancing": "Class Weight",
        "feature_set": "All (255)",
        "use_selected": False,
        "train_mode": "unbalanced",
        "estimator": RandomForestClassifier(
            n_estimators=150, max_depth=22, min_samples_leaf=5,
            class_weight="balanced_subsample", random_state=RANDOM_STATE, n_jobs=-1
        ),
    },
    {
        "name": "Random Forest (SMOTE)",
        "family": "Random Forest",
        "balancing": "SMOTE",
        "feature_set": "All (255)",
        "use_selected": False,
        "train_mode": "smote",
        "estimator": RandomForestClassifier(
            n_estimators=150, max_depth=22, min_samples_leaf=5,
            random_state=RANDOM_STATE, n_jobs=-1
        ),
    },
    {
        "name": "Random Forest (ROS, Selected 128)",
        "family": "Random Forest",
        "balancing": "RandomOverSampler",
        "feature_set": "Selected (128)",
        "use_selected": True,
        "train_mode": "ros",
        "estimator": RandomForestClassifier(
            n_estimators=150, max_depth=22, min_samples_leaf=5,
            random_state=RANDOM_STATE, n_jobs=-1
        ),
    },
    {
        "name": "HistGradientBoosting (Class-Weighted)",
        "family": "HistGradientBoosting",
        "balancing": "Class Weight",
        "feature_set": "All (255)",
        "use_selected": False,
        "train_mode": "unbalanced",
        "estimator": HistGradientBoostingClassifier(
            max_iter=80, learning_rate=0.08, max_leaf_nodes=45,
            min_samples_leaf=25, l2_regularization=1.0,
            early_stopping=True, class_weight="balanced", random_state=RANDOM_STATE
        ),
    },
    {
        "name": "HistGradientBoosting (SMOTE)",
        "family": "HistGradientBoosting",
        "balancing": "SMOTE",
        "feature_set": "All (255)",
        "use_selected": False,
        "train_mode": "smote",
        "estimator": HistGradientBoostingClassifier(
            max_iter=80, learning_rate=0.08, max_leaf_nodes=45,
            min_samples_leaf=25, l2_regularization=1.0,
            early_stopping=True, random_state=RANDOM_STATE
        ),
    },
    {
        "name": "Extra Trees (Class-Weighted)",
        "family": "Extra Trees",
        "balancing": "Class Weight",
        "feature_set": "All (255)",
        "use_selected": False,
        "train_mode": "unbalanced",
        "estimator": ExtraTreesClassifier(
            n_estimators=150, max_depth=24, min_samples_leaf=4,
            class_weight="balanced", random_state=RANDOM_STATE, n_jobs=-1
        ),
    },
]


def get_training_arrays(train_mode: str, use_selected: bool):
    """Return appropriate train and test matrices for an experiment."""
    if train_mode == "smote":
        X_tr, y_tr = X_train_smote, y_train_smote
    elif train_mode == "ros":
        X_tr, y_tr = X_train_ros, y_train_ros
    else:
        X_tr, y_tr = X_train_proc, y_train

    X_te = X_test_proc
    if use_selected:
        X_tr = X_tr[:, selected_mask]
        X_te = X_te[:, selected_mask]
    return X_tr, y_tr, X_te


def compute_metrics(y_true, y_pred, y_proba):
    """Compute multi-class classification and ROC-AUC metrics."""
    return {
        "Accuracy": accuracy_score(y_true, y_pred),
        "Balanced_Accuracy": balanced_accuracy_score(y_true, y_pred),
        "Macro_Precision": precision_score(y_true, y_pred, average="macro", zero_division=0),
        "Macro_Recall": recall_score(y_true, y_pred, average="macro", zero_division=0),
        "Macro_F1": f1_score(y_true, y_pred, average="macro", zero_division=0),
        "Weighted_F1": f1_score(y_true, y_pred, average="weighted", zero_division=0),
        "ROC_AUC_OvR_Macro": roc_auc_score(
            y_true, y_proba, multi_class="ovr", average="macro"
        ),
        "ROC_AUC_OvR_Weighted": roc_auc_score(
            y_true, y_proba, multi_class="ovr", average="weighted"
        ),
    }


# ------------------------------------------------------------
# 3. Train all models and record Train vs Test metrics
# ------------------------------------------------------------
results = []
trained_models = {}

for exp in experiments:
    name = exp["name"]
    t0 = time.perf_counter()
    X_tr, y_tr, X_te = get_training_arrays(exp["train_mode"], exp["use_selected"])

    clf = exp["estimator"]
    clf.fit(X_tr, y_tr)
    train_time = time.perf_counter() - t0

    y_tr_pred = clf.predict(X_tr)
    train_macro_f1 = f1_score(y_tr, y_tr_pred, average="macro", zero_division=0)
    train_acc = accuracy_score(y_tr, y_tr_pred)

    y_te_pred = clf.predict(X_te)
    y_te_proba = clf.predict_proba(X_te)
    test_metrics = compute_metrics(y_test, y_te_pred, y_te_proba)

    row = {
        "Model": name,
        "Algorithm": exp["family"],
        "Balancing": exp["balancing"],
        "Features": exp["feature_set"],
        "Train_Time_Sec": round(train_time, 2),
        "Train_Accuracy": round(train_acc, 4),
        "Train_Macro_F1": round(train_macro_f1, 4),
        "Overfit_Gap_F1": round(train_macro_f1 - test_metrics["Macro_F1"], 4),
    }
    for k, v in test_metrics.items():
        row[k] = round(v, 4)

    results.append(row)
    trained_models[name] = {
        "estimator": clf,
        "config": exp,
        "y_pred": y_te_pred,
        "y_proba": y_te_proba,
    }
    print(f"[{name}] Acc={row['Accuracy']:.4f} | BalAcc={row['Balanced_Accuracy']:.4f} | "
          f"MacroF1={row['Macro_F1']:.4f} | WeightedF1={row['Weighted_F1']:.4f} | "
          f"AUC(macro)={row['ROC_AUC_OvR_Macro']:.4f} | time={row['Train_Time_Sec']}s")

results_df = pd.DataFrame(results).sort_values(
    by=["Macro_F1", "Balanced_Accuracy", "ROC_AUC_OvR_Macro"],
    ascending=False
).reset_index(drop=True)

print("\n========== MODEL COMPARISON SUMMARY (TEST SET) ==========")
print(results_df[[
    "Model", "Balancing", "Accuracy", "Balanced_Accuracy",
    "Macro_F1", "Weighted_F1", "ROC_AUC_OvR_Macro", "Overfit_Gap_F1"
]].to_string(index=False))

results_df.to_csv(os.path.join(TABLE_PATH, "model_comparison_scores.csv"), index=False)

# ------------------------------------------------------------
# 4. 5-Fold Stratified Cross-Validation on Key Candidates
#    (Leak-free: SMOTE applied inside each CV fold via ImbPipeline)
# ------------------------------------------------------------
print("\n========== 5-FOLD STRATIFIED CROSS-VALIDATION (KEY CANDIDATES) ==========")
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

cv_candidates = [
    ("Logistic Regression (Class-Weighted)", LogisticRegression(
        C=1.0, max_iter=500, tol=1e-3, class_weight="balanced", random_state=RANDOM_STATE
    ), False),
    ("Logistic Regression (SMOTE)", LogisticRegression(
        C=1.0, max_iter=500, tol=1e-3, random_state=RANDOM_STATE
    ), True),
    ("Decision Tree (SMOTE)", DecisionTreeClassifier(
        max_depth=14, min_samples_leaf=15, random_state=RANDOM_STATE
    ), True),
    ("Random Forest (Class-Weighted)", RandomForestClassifier(
        n_estimators=100, max_depth=22, min_samples_leaf=5,
        class_weight="balanced_subsample", random_state=RANDOM_STATE, n_jobs=-1
    ), False),
    ("HistGradientBoosting (Class-Weighted)", HistGradientBoostingClassifier(
        max_iter=60, learning_rate=0.08, max_leaf_nodes=45,
        min_samples_leaf=25, l2_regularization=1.0,
        early_stopping=True, class_weight="balanced", random_state=RANDOM_STATE
    ), False),
]

cv_rows = []
for cname, est, use_smote in cv_candidates:
    if use_smote:
        pipe = ImbPipeline([
            ("smote", SMOTE(random_state=RANDOM_STATE)),
            ("clf", est),
        ])
    else:
        pipe = est

    cv_res = cross_validate(
        pipe, X_train_proc, y_train,
        cv=cv,
        scoring=["accuracy", "balanced_accuracy", "f1_macro", "f1_weighted"],
        n_jobs=1
    )
    cv_rows.append({
        "Model": cname,
        "CV_Accuracy_Mean": round(cv_res["test_accuracy"].mean(), 4),
        "CV_Accuracy_Std": round(cv_res["test_accuracy"].std(), 4),
        "CV_BalAcc_Mean": round(cv_res["test_balanced_accuracy"].mean(), 4),
        "CV_MacroF1_Mean": round(cv_res["test_f1_macro"].mean(), 4),
        "CV_MacroF1_Std": round(cv_res["test_f1_macro"].std(), 4),
        "CV_WeightedF1_Mean": round(cv_res["test_f1_weighted"].mean(), 4),
    })
    print(f"[CV: {cname}] MacroF1={cv_rows[-1]['CV_MacroF1_Mean']:.4f} +/- {cv_rows[-1]['CV_MacroF1_Std']:.4f} | "
          f"BalAcc={cv_rows[-1]['CV_BalAcc_Mean']:.4f} | Acc={cv_rows[-1]['CV_Accuracy_Mean']:.4f}")

cv_df = pd.DataFrame(cv_rows).sort_values(by="CV_MacroF1_Mean", ascending=False)
cv_df.to_csv(os.path.join(TABLE_PATH, "cross_validation_scores.csv"), index=False)

# ------------------------------------------------------------
# 5. Select Best Model & Serialize via pickle
# ------------------------------------------------------------
best_model_name = results_df.iloc[0]["Model"]
best_entry = trained_models[best_model_name]

print(f"\nSelected Best Model: {best_model_name}")

# Save all model predictions for Section 7 evaluation
eval_artifacts = {
    "results_df": results_df,
    "cv_df": cv_df,
    "trained_models": trained_models,
    "best_model_name": best_model_name,
}
with open(os.path.join(MODEL_PATH, "all_models_evaluation.pkl"), "wb") as f:
    pickle.dump(eval_artifacts, f)

# Save production-ready pickle bundle for Flask API deployment
production_bundle = {
    "model_name": best_model_name,
    "model": best_entry["estimator"],
    "preprocessor": bundle["preprocessor"],
    "label_encoder": bundle["label_encoder"],
    "class_names": class_names,
    "input_features": bundle["input_features"],
    "numeric_features": bundle["numeric_features"],
    "categorical_features": bundle["categorical_features"],
    "use_selected_features": best_entry["config"]["use_selected"],
    "selected_mask": selected_mask,
    "feature_names": bundle["feature_names"],
    "rare_classes_merged": bundle["rare_classes_merged"],
    "test_metrics": results_df.iloc[0].to_dict(),
}
best_pkl_path = os.path.join(MODEL_PATH, "best_robbery_model.pkl")
with open(best_pkl_path, "wb") as f:
    pickle.dump(production_bundle, f)

# Verify pickle deserialization round-trip
with open(best_pkl_path, "rb") as f:
    loaded_bundle = pickle.load(f)
sample_X = X_test_proc[:3, selected_mask] if loaded_bundle["use_selected_features"] else X_test_proc[:3]
sample_preds = loaded_bundle["label_encoder"].inverse_transform(
    loaded_bundle["model"].predict(sample_X)
)
print(f"Pickle serialization & deserialization verified. Sample predictions: {list(sample_preds)}")
print("Section 6: Predictive model building completed successfully.")
