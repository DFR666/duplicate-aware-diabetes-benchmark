# -*- coding: utf-8 -*-
"""Regenerate the SHAP bar figure with controlled layout (no clipped labels)."""
import os
import warnings

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.model_selection import GroupShuffleSplit
from sklearn.ensemble import RandomForestClassifier
from imblearn.over_sampling import SMOTE
import shap

warnings.filterwarnings("ignore")

DATA = os.environ.get("DIABETES_CSV",
                      r"C:\Users\Lenovo\Documents\sci project\diabetes.csv")
df = pd.read_csv(DATA)
feat = [c for c in df.columns if c != "Outcome"]
df["pid"] = df.groupby(feat, dropna=False).ngroup()

cols = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]
gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
tr_i, te_i = next(gss.split(df, df["Outcome"], groups=df["pid"]))
tr, te = df.iloc[tr_i].copy(), df.iloc[te_i].copy()
for c in cols:
    tr[c] = tr[c].replace(0, np.nan)
    te[c] = te[c].replace(0, np.nan)
med = tr[cols].median()
tr[cols] = tr[cols].fillna(med)
te[cols] = te[cols].fillna(med)


def add(d):
    d = d.copy()
    d["BMI_Category"] = pd.cut(d["BMI"], [0, 18.5, 25, 30, 100],
                               labels=["Underweight", "Normal", "Overweight", "Obese"])
    d["Age_Group"] = pd.cut(d["Age"], [0, 30, 45, 60, 100],
                            labels=["Young", "Middle", "Senior", "Elderly"])
    d["Glucose_Insulin_Ratio"] = d["Glucose"] / (d["Insulin"] + 1)
    return d


tr, te = add(tr), add(te)
tr = pd.get_dummies(tr, columns=["BMI_Category", "Age_Group"], drop_first=True)
te = pd.get_dummies(te, columns=["BMI_Category", "Age_Group"], drop_first=True)
te = te.reindex(columns=tr.columns, fill_value=0)

Xtr = tr.drop(columns=["Outcome", "pid"])
ytr = tr["Outcome"].values
Xte = te.drop(columns=["Outcome", "pid"])
Xres, yres = SMOTE(random_state=42).fit_resample(Xtr, ytr)

rf = RandomForestClassifier(random_state=42).fit(Xres, yres)
sv = shap.TreeExplainer(rf).shap_values(Xte)
if isinstance(sv, list):
    sv = sv[1]
elif getattr(sv, "ndim", 2) == 3:
    sv = sv[:, :, 1]

imp = pd.Series(np.abs(sv).mean(0), index=Xte.columns).sort_values(ascending=False).head(12)
pretty = {
    "Glucose": "Glucose",
    "Age": "Age (years)",
    "BMI_Category_Obese": "BMI: obese",
    "DiabetesPedigreeFunction": "Diabetes pedigree function",
    "Insulin": "Insulin",
    "BMI": "BMI (kg/m²)",
    "Glucose_Insulin_Ratio": "Glucose/insulin ratio",
    "Age_Group_Middle": "Age: middle",
    "SkinThickness": "Skin thickness",
    "Pregnancies": "Pregnancies",
    "BloodPressure": "Blood pressure",
    "Age_Group_Senior": "Age: senior",
}

plt.rcParams.update({"font.size": 10})
fig, ax = plt.subplots(figsize=(6.6, 4.2))
labels = [pretty.get(i, i) for i in imp.index][::-1]
ax.barh(labels, imp.values[::-1], color="#3B82C4")
ax.set_xlabel("Mean |SHAP value| (average impact on model output)")
ax.set_title("Random Forest, patient-grouped split", fontsize=10)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
fig.tight_layout()
OUT = os.environ.get("OUT_DIR", os.path.dirname(os.path.abspath(__file__)))
fig.savefig(os.path.join(OUT, "fig4_shap_grouped.png"), dpi=300)
print(imp.round(4).to_string())
