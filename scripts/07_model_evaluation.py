# -*- coding: utf-8 -*-
"""
SECTION 7: MODEL SCORING, EVALUATION, CONFUSION MATRICES & ROC ANALYSIS

Purpose:
1. Evaluate all trained models from Section 6 on the untouched held-out test set.
2. Quantify the impact of class balancing (Unbalanced vs Class-Weighted vs SMOTE).
3. Generate per-class classification metrics, 95% bootstrap confidence intervals,
   and slice-based error analysis (by Premises Type and Time of Day).
4. Plot and export:
   - Overall model performance comparison chart
   - Side-by-side normalized confusion matrices (Logistic Regression, Decision Tree, Best Model)
   - Detailed Best Model confusion matrix (Counts + Normalized Recall %)
   - Multi-class One-vs-Rest (OvR) ROC curves (per class + Macro/Micro + model comparison)
   - Per-class F1-score comparison (Unbalanced vs Balanced)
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

from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    roc_curve,
    auc,
    roc_auc_score,
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
)
from sklearn.preprocessing import label_binarize

# ------------------------------------------------------------
# 1. Directories and data loading
# ------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROCESSED_PATH = os.path.join(BASE_DIR, "data", "processed")
MODEL_PATH = os.path.join(BASE_DIR, "models")
FIGURE_PATH = os.path.join(BASE_DIR, "outputs", "figures")
TABLE_PATH = os.path.join(BASE_DIR, "outputs", "tables")

for path in [FIGURE_PATH, TABLE_PATH]:
    os.makedirs(path, exist_ok=True)

sns.set_theme(style="whitegrid", context="notebook", font_scale=1.0)
RANDOM_STATE = 42

with open(os.path.join(PROCESSED_PATH, "modelling_splits.pkl"), "rb") as f:
    splits = pickle.load(f)

with open(os.path.join(MODEL_PATH, "all_models_evaluation.pkl"), "rb") as f:
    eval_artifacts = pickle.load(f)

X_test_raw = splits["X_test_raw"]
y_test = splits["y_test"]
class_names = splits["class_names"]
n_classes = len(class_names)

results_df = eval_artifacts["results_df"]
cv_df = eval_artifacts["cv_df"]
trained_models = eval_artifacts["trained_models"]
best_model_name = eval_artifacts["best_model_name"]

short_names = [c.replace("Robbery - ", "").replace("Robbery ", "") for c in class_names]

print("\n========== SECTION 7: MODEL SCORING & EVALUATION ==========")
print(f"Evaluating {len(results_df)} models on {len(y_test)} untouched test occurrences.")
print(f"Best model selected: {best_model_name}")

# ------------------------------------------------------------
# 2. Best model detailed per-class classification report & OvR AUC
# ------------------------------------------------------------
best_entry = trained_models[best_model_name]
y_best_pred = best_entry["y_pred"]
y_best_proba = best_entry["y_proba"]

report_dict = classification_report(
    y_test, y_best_pred, target_names=class_names, output_dict=True, zero_division=0
)
report_df = pd.DataFrame(report_dict).T

y_test_bin = label_binarize(y_test, classes=list(range(n_classes)))
per_class_auc = {}
for idx, cls in enumerate(class_names):
    per_class_auc[cls] = roc_auc_score(y_test_bin[:, idx], y_best_proba[:, idx])

report_df["OvR_ROC_AUC"] = pd.Series(per_class_auc)
report_df.loc["macro avg", "OvR_ROC_AUC"] = np.mean(list(per_class_auc.values()))
report_df.loc["weighted avg", "OvR_ROC_AUC"] = roc_auc_score(
    y_test, y_best_proba, multi_class="ovr", average="weighted"
)

print("\n---------- BEST MODEL CLASSIFICATION REPORT ----------")
print(report_df.round(4).to_string())
report_df.round(4).reset_index().rename(columns={"index": "Class_Or_Summary"}).to_csv(
    os.path.join(TABLE_PATH, "best_model_classification_report.csv"), index=False
)

# ------------------------------------------------------------
# 3. Impact of balancing: Unbalanced vs Balanced comparison
# ------------------------------------------------------------
comparison_pairs = [
    ("Logistic Regression (Unbalanced)", "Logistic Regression (Class-Weighted)"),
    ("Logistic Regression (Unbalanced)", "Logistic Regression (SMOTE)"),
    ("Decision Tree (Unbalanced)", "Decision Tree (Class-Weighted)"),
    ("Decision Tree (Unbalanced)", "Decision Tree (SMOTE)"),
]

bal_rows = []
for unbal_name, bal_name in comparison_pairs:
    u_row = results_df[results_df["Model"] == unbal_name].iloc[0]
    b_row = results_df[results_df["Model"] == bal_name].iloc[0]
    bal_rows.append({
        "Unbalanced_Model": unbal_name,
        "Balanced_Model": bal_name,
        "Unbalanced_BalAcc": u_row["Balanced_Accuracy"],
        "Balanced_BalAcc": b_row["Balanced_Accuracy"],
        "Delta_BalAcc": round(b_row["Balanced_Accuracy"] - u_row["Balanced_Accuracy"], 4),
        "Unbalanced_MacroF1": u_row["Macro_F1"],
        "Balanced_MacroF1": b_row["Macro_F1"],
        "Delta_MacroF1": round(b_row["Macro_F1"] - u_row["Macro_F1"], 4),
    })

bal_comp_df = pd.DataFrame(bal_rows)
print("\n---------- IMPACT OF CLASS BALANCING ----------")
print(bal_comp_df.to_string(index=False))
bal_comp_df.to_csv(os.path.join(TABLE_PATH, "unbalanced_vs_balanced_comparison.csv"), index=False)

# ------------------------------------------------------------
# 4. 95% Bootstrap Confidence Intervals for Top & Minimum Required Models
# ------------------------------------------------------------
rng = np.random.default_rng(RANDOM_STATE)
n_boot = 500
key_models_for_ci = [
    best_model_name,
    "Random Forest (Class-Weighted)",
    "Logistic Regression (SMOTE)",
    "Logistic Regression (Unbalanced)",
    "Decision Tree (SMOTE)",
    "Decision Tree (Unbalanced)",
]
key_models_for_ci = list(dict.fromkeys([m for m in key_models_for_ci if m in trained_models]))

ci_rows = []
n_samples = len(y_test)
for mname in key_models_for_ci:
    yp = trained_models[mname]["y_pred"]
    acc_boots, bal_boots, f1_boots = [], [], []
    for _ in range(n_boot):
        idx = rng.integers(0, n_samples, size=n_samples)
        yt_b, yp_b = y_test[idx], yp[idx]
        acc_boots.append(accuracy_score(yt_b, yp_b))
        bal_boots.append(balanced_accuracy_score(yt_b, yp_b))
        f1_boots.append(f1_score(yt_b, yp_b, average="macro", zero_division=0))

    ci_rows.append({
        "Model": mname,
        "Accuracy": round(accuracy_score(y_test, yp), 4),
        "Acc_CI95_Low": round(np.percentile(acc_boots, 2.5), 4),
        "Acc_CI95_High": round(np.percentile(acc_boots, 97.5), 4),
        "Balanced_Accuracy": round(balanced_accuracy_score(y_test, yp), 4),
        "BalAcc_CI95_Low": round(np.percentile(bal_boots, 2.5), 4),
        "BalAcc_CI95_High": round(np.percentile(bal_boots, 97.5), 4),
        "Macro_F1": round(f1_score(y_test, yp, average="macro", zero_division=0), 4),
        "MacroF1_CI95_Low": round(np.percentile(f1_boots, 2.5), 4),
        "MacroF1_CI95_High": round(np.percentile(f1_boots, 97.5), 4),
    })

ci_df = pd.DataFrame(ci_rows)
print("\n---------- 95% BOOTSTRAP CONFIDENCE INTERVALS (500 RESAMPLES) ----------")
print(ci_df.to_string(index=False))
ci_df.to_csv(os.path.join(TABLE_PATH, "bootstrap_confidence_intervals.csv"), index=False)

# ------------------------------------------------------------
# 5. Slice-based error analysis (by Premises Type & Time of Day)
# ------------------------------------------------------------
slice_df = X_test_raw[["PREMISES_TYPE", "TIME_OF_DAY"]].copy()
slice_df["y_true"] = y_test
slice_df["y_pred"] = y_best_pred
slice_df["correct"] = (slice_df["y_true"] == slice_df["y_pred"]).astype(int)

slice_rows = []
for slice_col in ["PREMISES_TYPE", "TIME_OF_DAY"]:
    for val, grp in slice_df.groupby(slice_col, dropna=False):
        slice_rows.append({
            "Slice_Dimension": slice_col,
            "Slice_Value": str(val),
            "Test_Count": len(grp),
            "Accuracy": round(grp["correct"].mean(), 4),
            "Weighted_F1": round(f1_score(grp["y_true"], grp["y_pred"], average="weighted", zero_division=0), 4),
        })

slice_summary = pd.DataFrame(slice_rows)
print("\n---------- SLICE-BASED ERROR ANALYSIS (BEST MODEL) ----------")
print(slice_summary.to_string(index=False))
slice_summary.to_csv(os.path.join(TABLE_PATH, "slice_error_analysis.csv"), index=False)

# ------------------------------------------------------------
# 6. Visualization 10: Overall Model Comparison Chart
# ------------------------------------------------------------
plot_models = results_df.copy()
fig, ax = plt.subplots(figsize=(14, 7))
metrics_to_plot = ["Accuracy", "Balanced_Accuracy", "Macro_F1", "Weighted_F1", "ROC_AUC_OvR_Macro"]
melted = plot_models.melt(
    id_vars="Model", value_vars=metrics_to_plot, var_name="Metric", value_name="Score"
)
sns.barplot(data=melted, y="Model", x="Score", hue="Metric", ax=ax, palette="Set2")
ax.set_title("Model Performance Comparison on Untouched Test Set (9-Class Offence Prediction)",
             fontsize=14, fontweight="bold", pad=12)
ax.set_xlabel("Score (0.0 to 1.0)")
ax.set_ylabel("Model")
ax.set_xlim(0, 1.0)
ax.legend(title="Metric", bbox_to_anchor=(1.01, 1), loc="upper left")
plt.tight_layout()
plt.savefig(os.path.join(FIGURE_PATH, "10_model_comparison_scores.png"), dpi=300)
plt.close()

# ------------------------------------------------------------
# 7. Visualization 11: Side-by-Side Confusion Matrices
#    (Logistic Regression vs Decision Tree vs Best Model)
# ------------------------------------------------------------
cm_models = [
    "Logistic Regression (SMOTE)",
    "Decision Tree (SMOTE)",
    best_model_name,
]
# Ensure uniqueness if best model happens to be one of the two
if best_model_name in cm_models[:2]:
    cm_models = [
        "Logistic Regression (Unbalanced)",
        "Decision Tree (SMOTE)",
        best_model_name,
    ]

fig, axes = plt.subplots(1, 3, figsize=(23, 7))
for ax, mname in zip(axes, cm_models):
    yp = trained_models[mname]["y_pred"]
    cm_norm = confusion_matrix(y_test, yp, normalize="true") * 100
    sns.heatmap(
        cm_norm,
        annot=True,
        fmt=".1f",
        cmap="Blues",
        xticklabels=short_names,
        yticklabels=short_names,
        cbar=False,
        ax=ax,
        annot_kws={"size": 8},
    )
    m_row = results_df[results_df["Model"] == mname].iloc[0]
    ax.set_title(
        f"{mname}\nAcc={m_row['Accuracy']:.3f} | BalAcc={m_row['Balanced_Accuracy']:.3f} | "
        f"MacroF1={m_row['Macro_F1']:.3f}",
        fontsize=11,
        fontweight="bold",
        pad=10,
    )
    ax.set_xlabel("Predicted Offence")
    ax.set_ylabel("Actual Offence")
    ax.tick_params(axis="x", rotation=40)

plt.suptitle("Normalized Confusion Matrices (% Recall per Actual Class)",
             fontsize=15, fontweight="bold", y=1.02)
plt.tight_layout()
plt.savefig(os.path.join(FIGURE_PATH, "11_confusion_matrices_comparison.png"),
            dpi=300, bbox_inches="tight")
plt.close()

# ------------------------------------------------------------
# 8. Visualization 12: Detailed Best Model Confusion Matrix
# ------------------------------------------------------------
cm_raw = confusion_matrix(y_test, y_best_pred)
cm_pct = confusion_matrix(y_test, y_best_pred, normalize="true") * 100

fig, axes = plt.subplots(1, 2, figsize=(19, 7.5))
sns.heatmap(
    cm_raw, annot=True, fmt="d", cmap="YlGnBu",
    xticklabels=short_names, yticklabels=short_names, ax=axes[0]
)
axes[0].set_title(f"{best_model_name}\nConfusion Matrix (Raw Test Counts)",
                  fontsize=13, fontweight="bold")
axes[0].set_xlabel("Predicted Offence")
axes[0].set_ylabel("Actual Offence")
axes[0].tick_params(axis="x", rotation=35)

sns.heatmap(
    cm_pct, annot=True, fmt=".1f", cmap="YlGnBu",
    xticklabels=short_names, yticklabels=short_names, ax=axes[1]
)
axes[1].set_title(f"{best_model_name}\nConfusion Matrix (Row-Normalized Recall %)",
                  fontsize=13, fontweight="bold")
axes[1].set_xlabel("Predicted Offence")
axes[1].set_ylabel("Actual Offence")
axes[1].tick_params(axis="x", rotation=35)

plt.tight_layout()
plt.savefig(os.path.join(FIGURE_PATH, "12_best_model_confusion_matrix_detailed.png"),
            dpi=300, bbox_inches="tight")
plt.close()

# ------------------------------------------------------------
# 9. Visualization 13: Multi-Class ROC Curves (OvR + Model Comparison)
# ------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(18, 7.5))

# Left panel: Per-class OvR ROC curves for Best Model
fpr_dict, tpr_dict, roc_auc_dict = {}, {}, {}
for i in range(n_classes):
    fpr_dict[i], tpr_dict[i], _ = roc_curve(y_test_bin[:, i], y_best_proba[:, i])
    roc_auc_dict[i] = auc(fpr_dict[i], tpr_dict[i])
    axes[0].plot(
        fpr_dict[i], tpr_dict[i], linewidth=1.8,
        label=f"{short_names[i]} (AUC = {roc_auc_dict[i]:.3f})"
    )

# Macro-average ROC
all_fpr = np.unique(np.concatenate([fpr_dict[i] for i in range(n_classes)]))
mean_tpr = np.zeros_like(all_fpr)
for i in range(n_classes):
    mean_tpr += np.interp(all_fpr, fpr_dict[i], tpr_dict[i])
mean_tpr /= n_classes
macro_auc = auc(all_fpr, mean_tpr)

axes[0].plot(
    all_fpr, mean_tpr, color="black", linestyle="--", linewidth=2.6,
    label=f"Macro-Average (AUC = {macro_auc:.3f})"
)
axes[0].plot([0, 1], [0, 1], "k:", linewidth=1.2, label="Random Chance (AUC = 0.500)")
axes[0].set_title(f"Per-Class OvR ROC Curves — {best_model_name}",
                  fontsize=13, fontweight="bold")
axes[0].set_xlabel("False Positive Rate (FPR)")
axes[0].set_ylabel("True Positive Rate (TPR)")
axes[0].legend(loc="lower right", fontsize=8.5)

# Right panel: Macro-average ROC comparison across key algorithms
roc_compare_models = [
    "Logistic Regression (Unbalanced)",
    "Logistic Regression (SMOTE)",
    "Decision Tree (SMOTE)",
    "Random Forest (Class-Weighted)",
    best_model_name,
]
roc_compare_models = list(dict.fromkeys([m for m in roc_compare_models if m in trained_models]))

for mname in roc_compare_models:
    yp_prob = trained_models[mname]["y_proba"]
    m_fprs, m_tprs = {}, {}
    for i in range(n_classes):
        m_fprs[i], m_tprs[i], _ = roc_curve(y_test_bin[:, i], yp_prob[:, i])
    grid = np.unique(np.concatenate([m_fprs[i] for i in range(n_classes)]))
    avg_tpr = np.zeros_like(grid)
    for i in range(n_classes):
        avg_tpr += np.interp(grid, m_fprs[i], m_tprs[i])
    avg_tpr /= n_classes
    m_macro_auc = roc_auc_score(y_test, yp_prob, multi_class="ovr", average="macro")
    axes[1].plot(grid, avg_tpr, linewidth=2.2, label=f"{mname} (AUC = {m_macro_auc:.3f})")

axes[1].plot([0, 1], [0, 1], "k:", linewidth=1.2)
axes[1].set_title("Macro-Average OvR ROC Comparison Across Algorithms",
                  fontsize=13, fontweight="bold")
axes[1].set_xlabel("False Positive Rate (FPR)")
axes[1].set_ylabel("True Positive Rate (TPR)")
axes[1].legend(loc="lower right", fontsize=9)

plt.tight_layout()
plt.savefig(os.path.join(FIGURE_PATH, "13_roc_curves_ovr.png"), dpi=300)
plt.close()

# ------------------------------------------------------------
# 10. Visualization 14: Per-Class F1 Unbalanced vs Balanced
# ------------------------------------------------------------
unbal_rep = classification_report(
    y_test, trained_models["Logistic Regression (Unbalanced)"]["y_pred"],
    target_names=short_names, output_dict=True, zero_division=0
)
smote_rep = classification_report(
    y_test, trained_models["Logistic Regression (SMOTE)"]["y_pred"],
    target_names=short_names, output_dict=True, zero_division=0
)
best_rep = classification_report(
    y_test, y_best_pred,
    target_names=short_names, output_dict=True, zero_division=0
)

f1_comp_df = pd.DataFrame({
    "Offence": short_names,
    "LogReg (Unbalanced)": [unbal_rep[c]["f1-score"] for c in short_names],
    "LogReg (SMOTE)": [smote_rep[c]["f1-score"] for c in short_names],
    best_model_name: [best_rep[c]["f1-score"] for c in short_names],
}).melt(id_vars="Offence", var_name="Model", value_name="F1_Score")

plt.figure(figsize=(13, 6.5))
sns.barplot(data=f1_comp_df, x="Offence", y="F1_Score", hue="Model", palette="viridis")
plt.title("Per-Class F1-Score: Impact of Class Balancing & Non-Linear Ensemble",
          fontsize=14, fontweight="bold", pad=12)
plt.xlabel("Offence Class (Test Set)")
plt.ylabel("F1-Score")
plt.xticks(rotation=30, ha="right")
plt.ylim(0, 1.0)
plt.legend(loc="upper right")
plt.tight_layout()
plt.savefig(os.path.join(FIGURE_PATH, "14_per_class_f1_unbalanced_vs_balanced.png"), dpi=300)
plt.close()

print("\nGenerated evaluation tables & figures:")
print(" - outputs/tables/best_model_classification_report.csv")
print(" - outputs/tables/unbalanced_vs_balanced_comparison.csv")
print(" - outputs/tables/bootstrap_confidence_intervals.csv")
print(" - outputs/tables/slice_error_analysis.csv")
print(" - outputs/figures/10_model_comparison_scores.png")
print(" - outputs/figures/11_confusion_matrices_comparison.png")
print(" - outputs/figures/12_best_model_confusion_matrix_detailed.png")
print(" - outputs/figures/13_roc_curves_ovr.png")
print(" - outputs/figures/14_per_class_f1_unbalanced_vs_balanced.png")
print("\nSection 7: Model scoring & evaluation completed successfully.")
