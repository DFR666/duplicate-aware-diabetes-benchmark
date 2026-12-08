# Duplicate-aware diabetes benchmark

Code, results, and manuscript for the preprint:

> **Duplicate records inflate benchmark performance: a duplicate-aware evaluation of seven classifiers on a public diabetes dataset**

Fengrui Dong, Shandong Agricultural University

## What this is

A widely used public diabetes file contains 2,000 rows but only 744 unique feature vectors (patients).
Under a standard stratified random split, 86-95% of test rows have an exact replica in the training partition.
Seven classifiers trained on that split reach AUC up to 0.996.
When all rows of a patient are kept in one partition, AUC falls to 0.68-0.84 and the ranking of the classifiers reverses.

The repository holds the duplicate audit, both split protocols, per-seed results, figures, and the manuscript.

## Contents

| Path | Content |
|---|---|
| `experiment.py` | Duplicate audit, random split, patient-grouped split (20 seeds), figures |
| `make_fig2.py` | Redraws the AUC comparison chart from `summary.csv` |
| `make_fig4.py` | Redraws the SHAP bar chart |
| `build_preprint.py` | Builds the manuscript DOCX from the text and figures |
| `results_random.csv` | Per-seed metrics, Protocol A (random stratified split) |
| `results_grouped.csv` | Per-seed metrics, Protocol B (patient-grouped split) |
| `summary.csv` | Mean and SD over 20 seeds, both protocols |
| `audit.json` | Duplicate counts and per-seed train-test overlap |
| `fig1_replication.png` | Distribution of rows per patient |
| `fig2_auc_comparison.png` | AUC under both protocols |
| `fig3_roc.png` | ROC curves, seed 42 |
| `fig4_shap_grouped.png` | SHAP importance, grouped split |
| `paper/` | Preprint PDF and DOCX |

## Data

The file is distributed on Kaggle as **Frankfurt hospital dataset germany**:

https://www.kaggle.com/datasets/nehakatiyar/frankfurt-hospital-dataset-germany

- 2,000 rows, 8 features, binary outcome (684 positive, 1,316 negative)
- The copy used here has SHA-256 `989bbe5127322666f7f3c08effb9bbe3268b87d1bb02c3407fc889cdd626a515`
- The CSV is **not** redistributed in this repository. Its provenance is undocumented; check it before reuse.

The eight columns match the Pima Indians Diabetes dataset, a female-only cohort. Any model trained on this file applies only to women.

## Reproduce

```bash
python -m pip install -r requirements.txt

# Windows PowerShell
$env:DIABETES_CSV = "C:\path\to\diabetes.csv"
# or edit the DATA constant in experiment.py

python experiment.py      # writes CSVs, audit.json, fig1-fig4 (a few minutes on CPU)
python make_fig4.py       # optional: redraw fig4
python build_preprint.py  # rebuilds the DOCX (needs python-docx and the figures)
```

Set `OUT_DIR` to change the output folder (defaults to the script directory).

Protocol names in the code:

- `random` = `train_test_split(test_size=0.2, stratify=y, random_state=seed)`
- `grouped` = `GroupShuffleSplit(test_size=0.2, random_state=seed)` over patient IDs,
  where a patient is one unique feature vector.

## Results

Mean AUC over 20 seeds:

| Model | Random split | Grouped split | Change | Rank |
|---|---|---|---|---|
| Random Forest | 0.996 | 0.816 | 0.180 | 1 → 2 |
| LightGBM | 0.987 | 0.807 | 0.180 | 2 → 4 |
| XGBoost | 0.986 | 0.795 | 0.191 | 3 → 5 |
| Decision Tree | 0.967 | 0.678 | 0.289 | 4 → 7 |
| KNN | 0.903 | 0.719 | 0.183 | 5 → 6 |
| SVM | 0.900 | 0.815 | 0.085 | 6 → 3 |
| Logistic Regression | 0.854 | 0.844 | 0.010 | 7 → 1 |

Full metrics (accuracy, precision, recall, F1, AUC with SD) are in `summary.csv`.

## Citation

The preprint is not yet posted. If you use this code, please cite the manuscript in `paper/`:

```
Dong F. Duplicate records inflate benchmark performance: a duplicate-aware
evaluation of seven classifiers on a public diabetes dataset. Preprint. 2026.
```

Author: Fengrui Dong, ORCID 0009-0003-2466-3765, 2787840694@qq.com
