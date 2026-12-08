# -*- coding: utf-8 -*-
"""Redraw Fig. 2 from summary.csv with a precise title."""
import os

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.environ.get("OUT_DIR", os.path.dirname(os.path.abspath(__file__)))
s = pd.read_csv(os.path.join(OUT, "summary.csv"))

order = ["Logistic Regression", "Decision Tree", "Random Forest", "SVM",
         "KNN", "XGBoost", "LightGBM"]
labels = ["LR", "DT", "RF", "SVM", "KNN", "XGB", "LGBM"]

plt.rcParams.update({"font.size": 9, "figure.dpi": 300})
x = np.arange(len(order))
w = 0.36
fig, ax = plt.subplots(figsize=(7, 3.4))
for i, (protocol, color, name) in enumerate([
        ("random", "#C44E52", "Random split"),
        ("grouped", "#4C72B0", "Patient-grouped split")]):
    sub = s[s["protocol"] == protocol].set_index("model")
    means = sub["auc_mean"].reindex(order)
    sds = sub["auc_sd"].reindex(order)
    ax.bar(x + (i - 0.5) * w, means, w, yerr=sds, capsize=3, color=color,
           label=name)

ax.set_xticks(x)
ax.set_xticklabels(labels)
ax.set_ylabel("AUC (mean ± SD, 20 seeds)")
ax.set_ylim(0.5, 1.02)
ax.legend(frameon=False, fontsize=8)
ax.set_title("Duplicate leakage inflates every model and changes the ranking")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig2_auc_comparison.png"), dpi=300)
print("fig2 saved")
