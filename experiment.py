# -*- coding: utf-8 -*-
"""
Duplicate-aware benchmark of seven classifiers on a public diabetes dataset.

Protocols
---------
A. Naive: stratified random 80/20 split (the protocol used by the original study).
B. Grouped: split by unique feature vector ("patient"), so no replica of a
   patient can appear in both partitions.

Both protocols are repeated over 20 seeds.  SMOTE is applied to the training
partition only.
"""
import json
import os
import warnings

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split, GroupShuffleSplit
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, roc_auc_score, roc_curve)
from imblearn.over_sampling import SMOTE

warnings.filterwarnings("ignore")

DATA = os.environ.get("DIABETES_CSV",
                      r"C:\Users\Lenovo\Documents\sci project\diabetes.csv")
OUT = os.environ.get("OUT_DIR", os.path.dirname(os.path.abspath(__file__)))
os.makedirs(OUT, exist_ok=True)

SEEDS = list(range(42, 62))          # 20 seeds
ZERO_COLS = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]

# ----------------------------------------------------------------------
# Load and audit
# ----------------------------------------------------------------------
df = pd.read_csv(DATA)
feat = [c for c in df.columns if c != "Outcome"]
df["pid"] = df.groupby(feat, dropna=False).ngroup()   # patient = unique raw vector

audit = {
    "n_rows": int(len(df)),
    "n_unique_vectors": int(df["pid"].nunique()),
    "class_counts": {str(k): int(v) for k, v in df["Outcome"].value_counts().sort_index().items()},
    "replication_hist": {str(int(k)): int(v)
                         for k, v in df.groupby("pid").size().value_counts().sort_index().items()},
    "label_conflicts": int((df.groupby("pid")["Outcome"].nunique() > 1).sum()),
}

# ----------------------------------------------------------------------
# Preprocessing (identical to the original study)
# ----------------------------------------------------------------------
def preprocess(train, test, cols):
    train, test = train.copy(), test.copy()
    for c in cols:
        train[c] = train[c].replace(0, np.nan)
        test[c] = test[c].replace(0, np.nan)
    med = train[cols].median()
    train[cols] = train[cols].fillna(med)
    test[cols] = test[cols].fillna(med)

    def add(d):
        d = d.copy()
        d["BMI_Category"] = pd.cut(d["BMI"], [0, 18.5, 25, 30, 100],
                                   labels=["Underweight", "Normal", "Overweight", "Obese"])
        d["Age_Group"] = pd.cut(d["Age"], [0, 30, 45, 60, 100],
                                labels=["Young", "Middle", "Senior", "Elderly"])
        d["Glucose_Insulin_Ratio"] = d["Glucose"] / (d["Insulin"] + 1)
        return d

    train, test = add(train), add(test)
    train = pd.get_dummies(train, columns=["BMI_Category", "Age_Group"], drop_first=True)
    test = pd.get_dummies(test, columns=["BMI_Category", "Age_Group"], drop_first=True)
    test = test.reindex(columns=train.columns, fill_value=0)
    return train, test


def make_models(seed):
    return {
        "Logistic Regression": (LogisticRegression(max_iter=1000), True),
        "Decision Tree": (DecisionTreeClassifier(random_state=seed), False),
        "Random Forest": (RandomForestClassifier(random_state=seed), False),
        "SVM": (SVC(probability=True, random_state=seed), True),
        "KNN": (KNeighborsClassifier(), True),
        "XGBoost": (XGBClassifier(random_state=seed, eval_metric="logloss",
                                  verbosity=0, n_jobs=4), False),
        "LightGBM": (LGBMClassifier(random_state=seed, verbosity=-1), False),
    }


def run_once(tr_idx, te_idx, seed, protocol):
    tr, te = df.iloc[tr_idx], df.iloc[te_idx]
    tr, te = preprocess(tr, te, ZERO_COLS)
    y_tr, y_te = tr["Outcome"].values, te["Outcome"].values
    X_tr = tr.drop(columns=["Outcome", "pid"])
    X_te = te.drop(columns=["Outcome", "pid"])

    X_res, y_res = SMOTE(random_state=seed).fit_resample(X_tr, y_tr)
    scaler = StandardScaler()
    X_res_s = scaler.fit_transform(X_res)
    X_te_s = scaler.transform(X_te)

    rows = []
    for name, (model, scaled) in make_models(seed).items():
        a, b = (X_res_s, X_te_s) if scaled else (X_res, X_te)
        model.fit(a, y_res)
        pred = model.predict(b)
        prob = model.predict_proba(b)[:, 1]
        rows.append(dict(protocol=protocol, seed=seed, model=name,
                         accuracy=accuracy_score(y_te, pred),
                         precision=precision_score(y_te, pred),
                         recall=recall_score(y_te, pred),
                         f1=f1_score(y_te, pred),
                         auc=roc_auc_score(y_te, prob)))
    return pd.DataFrame(rows), tr, te, X_te, y_te


# ----------------------------------------------------------------------
# Protocol A: naive stratified random split
# ----------------------------------------------------------------------
naive_all, contamination = [], {}
for seed in SEEDS:
    tr_idx, te_idx = train_test_split(np.arange(len(df)), test_size=0.2,
                                      random_state=seed, stratify=df["Outcome"])
    res, tr, te, _, _ = run_once(tr_idx, te_idx, seed, "random")
    naive_all.append(res)

    # how many test rows have an exact replica in the training partition
    # (computed on the RAW feature values, before imputation)
    raw_tr, raw_te = df.iloc[tr_idx], df.iloc[te_idx]
    m = raw_te[feat].merge(raw_tr[feat].drop_duplicates(), how="inner", on=feat)
    contamination[str(seed)] = dict(
        test_rows=int(len(raw_te)),
        test_rows_with_twin=int(len(m)),
        train_patients=int(raw_tr["pid"].nunique()),
        test_patients=int(raw_te["pid"].nunique()),
        patient_overlap=int(len(set(raw_tr["pid"]) & set(raw_te["pid"]))),
    )

naive = pd.concat(naive_all, ignore_index=True)

# ----------------------------------------------------------------------
# Protocol B: patient-grouped split
# ----------------------------------------------------------------------
grouped_all, group_sizes = [], []
for seed in SEEDS:
    gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed)
    tr_idx, te_idx = next(gss.split(df, df["Outcome"], groups=df["pid"]))
    res, tr, te, _, _ = run_once(tr_idx, te_idx, seed, "grouped")
    grouped_all.append(res)
    group_sizes.append(dict(seed=seed, n_train_patients=int(tr["pid"].nunique()),
                            n_test_patients=int(te["pid"].nunique()),
                            n_train=int(len(tr)), n_test=int(len(te))))

grouped = pd.concat(grouped_all, ignore_index=True)
naive.to_csv(os.path.join(OUT, "results_random.csv"), index=False)
grouped.to_csv(os.path.join(OUT, "results_grouped.csv"), index=False)

summary = []
for protocol, frame in [("random", naive), ("grouped", grouped)]:
    g = frame.groupby("model")
    for m in g.groups:
        row = {"protocol": protocol, "model": m}
        for metric in ["accuracy", "precision", "recall", "f1", "auc"]:
            row[metric + "_mean"] = g[metric].mean()[m]
            row[metric + "_sd"] = g[metric].std()[m]
        summary.append(row)
summary = pd.DataFrame(summary)
summary.to_csv(os.path.join(OUT, "summary.csv"), index=False)

audit["contamination"] = contamination
audit["grouped_split_sizes"] = group_sizes
with open(os.path.join(OUT, "audit.json"), "w", encoding="utf-8") as f:
    json.dump(audit, f, indent=2, ensure_ascii=False)

print(summary.round(4).to_string(index=False))
print("\ncontamination (seed 42):", contamination["42"])
print("audit:", {k: v for k, v in audit.items()
                 if k not in ("contamination", "grouped_split_sizes")})

# ----------------------------------------------------------------------
# Figures
# ----------------------------------------------------------------------
plt.rcParams.update({"font.size": 9, "figure.dpi": 300})

# Fig 1: replication histogram
sizes = df.groupby("pid").size().value_counts().sort_index()
fig, ax = plt.subplots(figsize=(5, 3.2))
ax.bar(sizes.index.astype(str), sizes.values, color="#4C72B0")
for x, y in zip(sizes.index.astype(str), sizes.values):
    ax.text(x, y + 1, str(y), ha="center", va="bottom", fontsize=8)
ax.set_xlabel("Number of records sharing an identical feature vector")
ax.set_ylabel("Number of patients")
ax.set_title(f"{len(df):,} records, {df['pid'].nunique()} unique feature vectors")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig1_replication.png"), dpi=300)
plt.close(fig)

# Fig 2: AUC naive vs grouped
order = ["Logistic Regression", "Decision Tree", "Random Forest", "SVM",
         "KNN", "XGBoost", "LightGBM"]
x = np.arange(len(order))
w = 0.36
fig, ax = plt.subplots(figsize=(7, 3.4))
for i, (protocol, frame, color, label) in enumerate([
        ("naive", naive, "#C44E52", "Naive random split"),
        ("grouped", grouped, "#4C72B0", "Patient-grouped split")]):
    means = frame.groupby("model")["auc"].mean().reindex(order)
    sds = frame.groupby("model")["auc"].std().reindex(order)
    ax.bar(x + (i - 0.5) * w, means, w, yerr=sds, capsize=3, color=color, label=label)
ax.set_xticks(x)
ax.set_xticklabels(["LR", "DT", "RF", "SVM", "KNN", "XGB", "LGBM"])
ax.set_ylabel("AUC (mean ± SD, 20 seeds)")
ax.set_ylim(0.5, 1.02)
ax.legend(frameon=False, fontsize=8)
ax.set_title("Duplicate leakage inflates every model, and reverses the ranking")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig2_auc_comparison.png"), dpi=300)
plt.close(fig)

# Refit one representative split of each protocol (seed 42) for ROC + SHAP
tr_idx, te_idx = train_test_split(np.arange(len(df)), test_size=0.2,
                                  random_state=42, stratify=df["Outcome"])
_, tr_n, te_n, Xte_n, yte_n = run_once(tr_idx, te_idx, 42, "naive")
# NOTE: run_once already returns preprocessed frames; do NOT preprocess again.
Xtr_n = tr_n.drop(columns=["Outcome", "pid"])
ytr_n = tr_n["Outcome"].values
Xtr_n_res, ytr_n_res = SMOTE(random_state=42).fit_resample(Xtr_n, ytr_n)
Xte_n_f = te_n.drop(columns=["Outcome", "pid"])[Xtr_n_res.columns]

gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
gtr, gte = next(gss.split(df, df["Outcome"], groups=df["pid"]))
df_g = df.iloc[gtr]
df_gte = df.iloc[gte]
tr_g, te_g = preprocess(df_g, df_gte, ZERO_COLS)
Xtr_g = tr_g.drop(columns=["Outcome", "pid"])
ytr_g = tr_g["Outcome"].values
Xtr_g_res, ytr_g_res = SMOTE(random_state=42).fit_resample(Xtr_g, ytr_g)
Xte_g = te_g.drop(columns=["Outcome", "pid"])[Xtr_g_res.columns]
yte_g = te_g["Outcome"].values

rf_n = RandomForestClassifier(random_state=42).fit(Xtr_n_res, ytr_n_res)
rf_g = RandomForestClassifier(random_state=42).fit(Xtr_g_res, ytr_g_res)
lr_g_pipe = StandardScaler().fit(Xtr_g_res)
lr_g = LogisticRegression(max_iter=1000).fit(lr_g_pipe.transform(Xtr_g_res), ytr_g_res)

# Fig 3: ROC
fig, ax = plt.subplots(figsize=(5, 4))
for model, Xte_, yte_, color, ls in [
        (rf_n, Xte_n_f, te_n["Outcome"].values, "#C44E52", "-"),
        (rf_g, Xte_g, yte_g, "#4C72B0", "-"),
        (lr_g, lr_g_pipe.transform(Xte_g), yte_g, "#55A868", "--")]:
    prob = model.predict_proba(Xte_)[:, 1]
    a = roc_auc_score(yte_, prob)
    fpr, tpr, _ = roc_curve(yte_, prob)
    label = {"#C44E52": f"RF, naive split (AUC {a:.3f})",
             "#4C72B0": f"RF, grouped split (AUC {a:.3f})",
             "#55A868": f"LR, grouped split (AUC {a:.3f})"}[color]
    ax.plot(fpr, tpr, color=color, ls=ls, label=label)
ax.plot([0, 1], [0, 1], "k:", lw=0.8)
ax.set_xlabel("False positive rate")
ax.set_ylabel("True positive rate")
ax.legend(frameon=False, fontsize=7, loc="lower right")
ax.set_title("ROC under the two split protocols (seed 42)")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig3_roc.png"), dpi=300)
plt.close(fig)

# Fig 4: SHAP under grouped split (Random Forest)
try:
    import shap
    explainer = shap.TreeExplainer(rf_g)
    sv = explainer.shap_values(Xte_g)
    if isinstance(sv, list):
        sv = sv[1]
    elif getattr(sv, "ndim", 2) == 3:
        sv = sv[:, :, 1]
    fig = plt.figure(figsize=(6, 4))
    shap.summary_plot(sv, Xte_g, plot_type="bar", show=False)
    plt.title("Mean |SHAP|, Random Forest on the grouped split", fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "fig4_shap_grouped.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)
except Exception as e:  # noqa: BLE001
    print("SHAP failed:", repr(e))

print("\nDONE")
