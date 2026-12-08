# -*- coding: utf-8 -*-
"""Build the preprint version of the duplicate-aware benchmark manuscript."""
import os

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

OUT = os.path.dirname(os.path.abspath(__file__))
FIG = OUT

doc = Document()

# ---------------- page & styles ----------------
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
for attr in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
    setattr(sec, attr, Cm(2.5))

normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(12)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
pf = normal.paragraph_format
pf.line_spacing = 1.5
pf.space_after = Pt(6)
pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

for name, size in (("Heading 1", 14), ("Heading 2", 12), ("Heading 3", 12)):
    st = doc.styles[name]
    st.font.name = "Times New Roman"
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor(0, 0, 0)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    st.paragraph_format.space_before = Pt(12)
    st.paragraph_format.space_after = Pt(6)
    st.paragraph_format.keep_with_next = True


def para(text, style=None, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph(style=style)
    p.alignment = align
    p.add_run(text)
    return p


def rich(parts, style=None, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph(style=style)
    p.alignment = align
    for text, bold in parts:
        r = p.add_run(text)
        r.bold = bold
    return p


def caption(label, text, align=WD_ALIGN_PARAGRAPH.LEFT):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    r1 = p.add_run(label + " ")
    r1.bold = True
    r1.font.size = Pt(9)
    r2 = p.add_run(text)
    r2.font.size = Pt(9)
    return p


def shade(cell, hex_fill="EFEFEF"):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def table(headers, rows, widths=None, font=9):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(font)
        shade(cell)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(str(val))
            r.font.size = Pt(font)
    if widths:
        for i, w in enumerate(widths):
            for row in t.rows:
                row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def figure(path, width_cm, label, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(path, width=Cm(width_cm))
    caption(label, text, align=WD_ALIGN_PARAGRAPH.CENTER)


# ================= TITLE PAGE =================
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(24)
r = p.add_run("Duplicate records inflate benchmark performance: a duplicate-aware "
              "evaluation of seven classifiers on a public diabetes dataset")
r.bold = True
r.font.size = Pt(16)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(18)
p.add_run("Fengrui Dong").font.size = Pt(12)
p.add_run("\u00b9").font.size = Pt(10)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("\u00b9 College of Information Science and Engineering, Shandong Agricultural "
              "University, Taian 271000, Shandong, China")
r.font.size = Pt(10)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Corresponding author: Fengrui Dong, 2787840694@qq.com, "
              "ORCID 0009-0003-2466-3765")
r.font.size = Pt(10)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Preprint")
r.font.size = Pt(10)
r.italic = True

# ================= ABSTRACT =================
doc.add_heading("Abstract", level=1)

rich([("Background: ", True), (
    "Machine-learning benchmarks on public clinical datasets usually rest on one random "
    "train-test split. If a file holds several rows for the same person, a random split can "
    "put replicas of that person on both sides, and part of the reported accuracy measures "
    "recall of training rows rather than generalization. How large this effect can be is "
    "rarely measured.", False)])

rich([("Methods: ", True), (
    "We audited a public diabetes file of 2,000 rows with eight clinical features. Each "
    "unique feature vector was treated as one patient. Seven classifiers (Logistic "
    "Regression, Decision Tree, Random Forest, SVM, KNN, XGBoost, LightGBM) ran under two "
    "protocols over 20 seeds: a stratified 80/20 random split, the usual practice for this "
    "file, and a split that keeps all rows of a patient in one partition. Preprocessing and "
    "training-only SMOTE were identical. SHAP was used to interpret the Random Forest.",
    False)])

rich([("Results: ", True), (
    "The file held 744 unique feature vectors, each repeated one to six times. Under the "
    "random split, 86-95% of test rows (mean 90%) had an exact replica in training, and "
    "91-97% of test patients also appeared in training. Mean AUC was 0.996 for Random "
    "Forest, 0.987 for LightGBM and 0.986 for XGBoost; Logistic Regression was last at "
    "0.854. With patients kept apart, AUC fell to 0.844 for Logistic Regression, which then "
    "ranked first, 0.816 for Random Forest, and 0.678 for Decision Tree. The ranking "
    "reversed, and the drop was largest for models able to memorize single rows. SHAP "
    "rankings changed little: glucose stayed first, followed by age and obesity category.",
    False)])

rich([("Conclusions: ", True), (
    "On this file, a routine random split overstates AUC by up to 0.29 and can reverse the "
    "order of classifiers. Duplicate rows need to be found before splitting, and benchmark "
    "numbers reported on this and similar files should be revisited. The audit script and "
    "corrected results are provided.", False)])

rich([("Keywords: ", True), (
    "diabetes prediction; data leakage; duplicate records; patient-grouped splitting; "
    "benchmark evaluation; SHAP", False)])

# ================= BACKGROUND =================
doc.add_heading("Background", level=1)

para("Diabetes mellitus is a chronic metabolic disease defined by persistent hyperglycemia. "
     "Poor glycemic control over years raises the risk of cardiovascular disease, "
     "nephropathy, and retinopathy. In 2021 the International Diabetes Federation estimated "
     "537 million adults with diabetes worldwide and projected 783 million by 2045 [1]. Many "
     "cases are found only after complications appear, so tools that flag risk early still "
     "matter.")

para("Machine learning is now routine in chronic-disease prediction, including "
     "cardiovascular disease, cancer, and kidney disease [2, 3]. The Pima Indians Diabetes "
     "dataset has been a standard test bed for decades. Studies on it often report that "
     "ensembles beat single classifiers [4, 5], and analyses with logistic regression and "
     "decision trees have highlighted glucose, BMI, pregnancy history, and age as main risk "
     "factors [6]. Zero entries in the file's physiological variables are normally read as "
     "missing and imputed [4, 5]; class imbalance is usually handled with SMOTE [7].")

para("A benchmark is only as good as its test set. Leakage has been documented in at least "
     "17 fields and is a common reason for results that cannot be reproduced [18]. Clinical "
     "prediction has paid most attention to label leakage, where outcome information enters "
     "the inputs [19], and to preprocessing leakage, where imputation or scaling is fitted "
     "before the split. A third route gets less attention: duplicated rows. A public file "
     "may hold several rows for the same person, from repeat visits, data entry, or "
     "resampling. A random split then sends replicas to both partitions. Nothing in the code "
     "looks wrong. The split, the imputer, and the sampler are used as intended, and the "
     "test set is still not independent.")

para("We quantify this on a public diabetes file that reproduces the Pima feature set. We "
     "audit the file for duplicates, compare a random split with a patient-grouped split "
     "across seven classifiers and 20 seeds, and report the corrected benchmark with a SHAP "
     "analysis. The comparison shows how much of the usual benchmark comes from duplication, "
     "and why the ranking of models changes once duplicates are kept apart.")

# ================= METHODS =================
doc.add_heading("Methods", level=1)

doc.add_heading("Dataset", level=2)
para("The file is distributed on Kaggle as \u201cFrankfurt hospital dataset germany\u201d, also "
     "circulated as the Frankfurt Hospital Germany Diabetes Dataset "
     "(https://www.kaggle.com/datasets/nehakatiyar/frankfurt-hospital-dataset-germany). It "
     "has 2,000 rows and eight features: Pregnancies, Glucose, BloodPressure, SkinThickness, "
     "Insulin, BMI, DiabetesPedigreeFunction, and Age. Outcome is binary, with 684 positive "
     "and 1,316 negative rows (34:66). The copy analyzed here has 2,000 rows and SHA-256 "
     "989bbe5127322666f7f3c08effb9bbe3268b87d1bb02c3407fc889cdd626a515.")
para("The eight columns are those of the Pima Indians Diabetes dataset, a cohort recruited "
     "from women of Pima heritage in Arizona. The Kaggle page gives no description, no "
     "license, and no account of how the 2,000 rows were produced or how they relate to any "
     "clinic. We could not verify the hospital attribution, so the file is treated as a "
     "de-identified benchmark of uncertain provenance. Because Pregnancies is included, a "
     "model trained here applies only to women.")

doc.add_heading("Duplicate audit", level=2)
para("Rows were compared on the eight raw values, before imputation. Rows with identical "
     "values were assigned the same patient identifier, so \u201cpatient\u201d here means one "
     "unique feature vector. The definition is strict: rows that differ slightly are not "
     "grouped even when they could come from the same woman, so any duplication reported is "
     "a lower bound. Labels were checked within each identifier; no group carried both "
     "outcomes. For each split we counted the share of test rows with an exact replica in "
     "training and the share of test patients also present in training.")

doc.add_heading("Preprocessing", level=2)
para("Zero entries in Glucose, BloodPressure, SkinThickness, Insulin, and BMI were set to "
     "missing (0.65%, 4.5%, 28.65%, 47.8%, and 1.4% of entries). Medians came from the "
     "training partition only. Three variables were added: BMI in four WHO categories, age "
     "in four bins (cut points 30, 45, and 60 years), and a glucose-to-insulin ratio, "
     "Glucose/(Insulin+1). One-hot encoding with the first category dropped left 15 "
     "features. Both protocols used the same preprocessing.")

doc.add_heading("Split protocols", level=2)
para("Protocol A is the usual approach: a stratified 80/20 split over rows, with no "
     "constraint on patient identity. Protocol B splits over patient identifiers with "
     "GroupShuffleSplit (20% test), so every row of a patient stays in one partition. Both "
     "were repeated for seeds 42-61. Protocol A always puts 400 rows in test. Protocol B "
     "always puts 149 patients in test; test rows vary between 386 and 419 because patients "
     "contribute different numbers of replicas.")

doc.add_heading("Class imbalance", level=2)
para("SMOTE (five neighbors, seed matched to the split) was fitted on the training partition "
     "only. The test partition kept its original class mix. No sampler touched test data "
     "under either protocol.")

doc.add_heading("Classifiers", level=2)
para("Seven classifiers were compared: Logistic Regression [9], Decision Tree [10], Random "
     "Forest [11], Support Vector Machine [12], K-Nearest Neighbors [13], XGBoost [14], and "
     "LightGBM [15]. All ran with default hyperparameters apart from the settings needed for "
     "a common interface: max_iter = 1000 for Logistic Regression, fixed random_state for "
     "the tree models and boosting libraries, probability = True for the SVM, and "
     "eval_metric = 'logloss' for XGBoost. Logistic Regression, SVM, and KNN used "
     "standardized features; tree models used the raw scale. Implementations came from "
     "scikit-learn [16], XGBoost, and LightGBM.")

doc.add_heading("Evaluation metrics", level=2)
para("Accuracy, precision, recall, and F1 were computed at a 0.5 threshold. AUC used "
     "predicted probabilities. Each metric is reported as the mean and standard deviation "
     "over the 20 splits.")

doc.add_heading("Interpretability", level=2)
para("SHAP [8] was applied to the Random Forest trained on the grouped split (seed 42) with "
     "TreeExplainer. Mean absolute SHAP values for the positive class ranked the features. "
     "The values describe this fitted model on this dataset, not causal effects.")

doc.add_heading("Software and reproducibility", level=2)
para("Runs used a 64-bit Windows 11 machine (Intel Core i7-12700H, 32 GB RAM), Python 3.14.6 "
     "(Anaconda), scikit-learn 1.9.0, XGBoost 3.3.0, LightGBM 4.7.0, imbalanced-learn "
     "0.14.2, and SHAP 0.52.0. Seeds are 42-61 throughout. The audit script, experiment "
     "script, per-seed tables, and figure code are provided as supplementary material and "
     "will be posted to a public repository.")

# ================= RESULTS =================
doc.add_heading("Results", level=1)

doc.add_heading("The file has far fewer patients than rows", level=2)
para("The file has 2,000 rows and 744 unique feature vectors (Figure 1). Fourteen vectors "
     "appear once, 272 twice, 404 three times, 41 four times, 12 five times, and one six "
     "times; the mean is 2.7 rows per patient. No vector carries both labels.")
figure(os.path.join(FIG, "fig1_replication.png"), 12,
       "Figure 1.", "Replication structure of the dataset. Each bar counts patients (unique "
       "feature vectors) by the number of rows that share the same eight values. The 2,000 "
       "rows correspond to 744 unique feature vectors.")
para("The effect on evaluation is immediate. Under the random split, 86-95% of test rows "
     "(mean 90%; 380 of 400 at seed 42) had an exact replica in training, and 91-97% of "
     "test patients (mean 94%) appeared in training as well. Protocol B removes the overlap "
     "by construction (Table 1).")
caption("Table 1.", "Duplicate audit and train-test overlap under the two protocols.",
        align=WD_ALIGN_PARAGRAPH.LEFT)
table(["Quantity", "Value"],
      [["Rows", "2,000"],
       ["Unique feature vectors (patients)", "744"],
       ["Rows per patient", "1-6 (mean 2.7)"],
       ["Label conflicts within a patient", "0"],
       ["Random split: test rows with an exact replica in training", "86-95% (mean 90%)"],
       ["Random split: test patients also present in training", "91-97% (mean 94%)"],
       ["Grouped split: test rows with an exact replica in training", "0"],
       ["Grouped split: test patients / test rows (seed 42)", "149 / 410"]],
      widths=[11, 5])

doc.add_heading("The random split reproduces the familiar benchmark", level=2)
para("With Protocol A, the tree models came close to perfect separation (Table 2). AUC was "
     "0.996 \u00b1 0.002 for Random Forest, 0.987 \u00b1 0.007 for LightGBM, 0.986 \u00b1 "
     "0.008 for XGBoost, and 0.967 \u00b1 0.013 for Decision Tree. Models that cannot "
     "memorize single rows trailed: KNN 0.903 \u00b1 0.015, SVM 0.900 \u00b1 0.012, and "
     "Logistic Regression 0.854 \u00b1 0.014. At seed 42 the same protocol gives Random "
     "Forest AUC 0.9971 and F1 0.9745, the curves shown in Figure 3. This is the pattern "
     "reported in the literature: ensembles ahead, the linear model behind.")
caption("Table 2.", "Protocol A (random stratified split), mean (SD) over 20 seeds.",
        align=WD_ALIGN_PARAGRAPH.LEFT)
table(["Model", "Accuracy", "Precision", "Recall", "F1", "AUC"],
      [["Logistic Regression", "0.784 (0.017)", "0.676 (0.025)", "0.711 (0.033)", "0.693 (0.025)", "0.854 (0.014)"],
       ["Decision Tree", "0.969 (0.010)", "0.952 (0.023)", "0.960 (0.029)", "0.955 (0.015)", "0.967 (0.013)"],
       ["Random Forest", "0.971 (0.012)", "0.953 (0.025)", "0.965 (0.023)", "0.959 (0.017)", "0.996 (0.002)"],
       ["SVM", "0.819 (0.018)", "0.716 (0.027)", "0.781 (0.036)", "0.747 (0.024)", "0.900 (0.012)"],
       ["KNN", "0.800 (0.017)", "0.680 (0.024)", "0.789 (0.037)", "0.730 (0.024)", "0.903 (0.015)"],
       ["XGBoost", "0.968 (0.012)", "0.944 (0.026)", "0.965 (0.026)", "0.954 (0.018)", "0.986 (0.008)"],
       ["LightGBM", "0.970 (0.011)", "0.945 (0.027)", "0.969 (0.019)", "0.956 (0.016)", "0.987 (0.007)"]],
      widths=[3.6, 2.5, 2.5, 2.5, 2.5, 2.4])

doc.add_heading("Keeping patients apart removes most of the performance", level=2)
para("Protocol B lowered every model (Table 3). Logistic Regression led with AUC 0.844 "
     "\u00b1 0.022, accuracy 0.768 \u00b1 0.022, and F1 0.683 \u00b1 0.038. Random Forest "
     "followed at 0.816 \u00b1 0.028, then SVM (0.815 \u00b1 0.035), LightGBM (0.807 \u00b1 "
     "0.031), and XGBoost (0.795 \u00b1 0.032). KNN reached 0.719 \u00b1 0.029 and Decision "
     "Tree 0.678 \u00b1 0.043.")
caption("Table 3.", "Protocol B (patient-grouped split), mean (SD) over 20 seeds.",
        align=WD_ALIGN_PARAGRAPH.LEFT)
table(["Model", "Accuracy", "Precision", "Recall", "F1", "AUC"],
      [["Logistic Regression", "0.768 (0.022)", "0.647 (0.051)", "0.728 (0.060)", "0.683 (0.038)", "0.844 (0.022)"],
       ["Decision Tree", "0.700 (0.035)", "0.561 (0.067)", "0.607 (0.079)", "0.581 (0.064)", "0.678 (0.043)"],
       ["Random Forest", "0.748 (0.035)", "0.632 (0.061)", "0.655 (0.081)", "0.640 (0.054)", "0.816 (0.028)"],
       ["SVM", "0.735 (0.035)", "0.604 (0.066)", "0.675 (0.074)", "0.636 (0.060)", "0.815 (0.035)"],
       ["KNN", "0.682 (0.027)", "0.535 (0.068)", "0.609 (0.060)", "0.568 (0.057)", "0.719 (0.029)"],
       ["XGBoost", "0.741 (0.027)", "0.619 (0.055)", "0.660 (0.068)", "0.636 (0.042)", "0.795 (0.032)"],
       ["LightGBM", "0.741 (0.035)", "0.618 (0.060)", "0.657 (0.087)", "0.634 (0.061)", "0.807 (0.031)"]],
      widths=[3.6, 2.5, 2.5, 2.5, 2.5, 2.4])

doc.add_heading("The size of the drop tracks model capacity", level=2)
para("The drop separates the models into two groups (Table 4, Figure 2). Decision Tree lost "
     "0.289 AUC; XGBoost, KNN, Random Forest, and LightGBM lost 0.180-0.191; SVM lost 0.085; "
     "Logistic Regression lost 0.010. Models with enough capacity to store individual "
     "training rows gain most from duplication. A regularized linear model, which has to "
     "compress the data into a handful of coefficients, gains almost nothing. KNN is the "
     "extreme case: an exact replica is by construction its own nearest neighbor.")
para("The ranking turned over as well. Logistic Regression went from last to first, Decision "
     "Tree from fourth to last. Random Forest, the strongest model under leakage, slipped to "
     "second. Figure 3 shows the seed-42 ROC curves: AUC 0.997 for the random-split Random "
     "Forest, 0.754 for the same model on the grouped split, and 0.789 for Logistic "
     "Regression.")
caption("Table 4.", "AUC under the two protocols, inflation, and rank change.",
        align=WD_ALIGN_PARAGRAPH.LEFT)
table(["Model", "AUC, random", "AUC, grouped", "\u0394AUC", "Rank (random \u2192 grouped)"],
      [["Random Forest", "0.996", "0.816", "0.180", "1 \u2192 2"],
       ["LightGBM", "0.987", "0.807", "0.180", "2 \u2192 4"],
       ["XGBoost", "0.986", "0.795", "0.191", "3 \u2192 5"],
       ["Decision Tree", "0.967", "0.678", "0.289", "4 \u2192 7"],
       ["KNN", "0.903", "0.719", "0.183", "5 \u2192 6"],
       ["SVM", "0.900", "0.815", "0.085", "6 \u2192 3"],
       ["Logistic Regression", "0.854", "0.844", "0.010", "7 \u2192 1"]],
      widths=[4.2, 2.8, 2.8, 2.2, 4.0])
figure(os.path.join(FIG, "fig2_auc_comparison.png"), 15,
       "Figure 2.", "AUC under the random and patient-grouped splits (mean \u00b1 SD over 20 "
       "seeds). Every model loses performance when replicas of a patient stay in one "
       "partition, and the ranking changes.")
figure(os.path.join(FIG, "fig3_roc.png"), 12,
       "Figure 3.", "ROC curves for the seed-42 split. The random-split Random Forest is "
       "tested on 400 rows, 95% of which duplicate a training row; on the grouped split the "
       "same model reaches AUC 0.754 and Logistic Regression 0.789.")

doc.add_heading("Interpretation holds up better than performance", level=2)
para("Glucose stayed on top under Protocol B (mean |SHAP| 0.124), followed by age (0.060), "
     "the obese BMI category (0.053), diabetes pedigree function (0.041), insulin (0.041), "
     "and BMI (0.039) (Figure 4). The clinical reading survives the change of protocol: "
     "glucose drives the prediction and the BMI-age group follows. Age and BMI swap places "
     "relative to the random-split fit, and the magnitudes shrink. Part of the weight on the "
     "binned BMI and age variables comes from overlap with their continuous versions, since "
     "both are in the feature set.")
figure(os.path.join(FIG, "fig4_shap_grouped.png"), 13,
       "Figure 4.", "Mean absolute SHAP values for the Random Forest trained on the grouped "
       "split. Glucose remains dominant; age, obesity category, diabetes pedigree function, "
       "insulin, and BMI follow.")

# ================= DISCUSSION =================
doc.add_heading("Discussion", level=1)
para("The same file and the same pipeline gave AUC 0.996 or 0.816 depending on how the rows "
     "were divided. That gap is not a rounding error; it changes which model looks best. "
     "Under the random split, tree ensembles win and the linear model trails. With patients "
     "kept apart, Logistic Regression is the best of the seven.")
para("The size of the drop points to memorization. A model can exploit a duplicated test row "
     "only if it can store the matching training row. Decision Tree, the ensembles, and KNN "
     "lose 0.18-0.29 AUC; a regularized logistic regression loses 0.01. The ranking reversal "
     "follows from the same mechanism: the random split rewards exactly the models that are "
     "most exposed to duplication.")
para("This has consequences for the literature built on this file. AUC above 0.99 from eight "
     "routine clinical variables sits uneasily with the overlap between diabetic and "
     "non-diabetic patients. The grouped estimate, AUC 0.84 and accuracy 0.77, is closer to "
     "what these variables can support. Papers that report single-split results on this "
     "dataset should be re-run with duplicate-aware splits before their numbers drive model "
     "selection or clinical claims.")
para("In the leakage taxonomy, duplicated rows are a data-assembly problem [18]. They differ "
     "from label leakage [19], where outcome information enters the inputs, and from "
     "preprocessing leakage, where the order of operations is wrong. They are invisible in "
     "code review: every function is used correctly. Only the data reveal them, which is why "
     "dataset-level checks belong next to pipeline-level checks.")
para("Interpretation held up better than performance. Glucose remained the top feature under "
     "both protocols, in line with clinical knowledge [17], and the BMI-age group followed. "
     "SHAP describes the relationships a model has learned; those relationships can be "
     "roughly right while the performance estimate is wrong. Clinicians' trust in "
     "explanations depends on their relevance [20], and an explanation should not be used to "
     "certify a model whose test set was not independent.")
para("The practical steps are short. Audit public files for duplicate rows before "
     "benchmarking. Split by patient or source, not by row. Report unique patients and "
     "effective sample size next to the row count, and repeat the split to show the spread. "
     "Each check takes minutes and would have caught the error measured here.")
para("Three limits bound the claims. The audit covers one file, and the duplicate definition "
     "is strict, so the measured contamination is a lower bound. The grouped split leaves "
     "about 744 patients, which widens the spread across seeds. All models used default "
     "hyperparameters, so the comparison describes standard configurations; tuning could "
     "change the margins. The feature set is female-only and of unverified provenance, and "
     "no external validation was run.")

doc.add_heading("Conclusions", level=1)
para("A public diabetes file used widely for benchmarking holds 2,000 rows from 744 "
     "patients. A random split lets replicas cross into test, lifting AUC to 0.996 and "
     "producing the familiar story that ensembles beat linear models. Keeping patients in "
     "one partition brings AUC to 0.84 and reverses the order: Logistic Regression first, "
     "Decision Tree last. The drop tracks model capacity, which ties the inflation to "
     "memorization. Duplicate audits and patient-level splits should be routine for "
     "benchmarks on public clinical data, and results reported on this file should be "
     "checked again.")

# ================= SUPPLEMENTARY =================
doc.add_heading("Supplementary material", level=1)
para("experiment.py (duplicate audit, both split protocols, all figures); results_random.csv "
     "and results_grouped.csv (per-seed metrics); summary.csv; audit.json; fig1-fig4.png "
     "(300 dpi); build_preprint.py (manuscript source).")

# ================= ABBREVIATIONS =================
doc.add_heading("Abbreviations", level=1)
for line in [
    "AUC: Area Under the Receiver Operating Characteristic Curve",
    "BMI: Body Mass Index",
    "DT: Decision Tree",
    "KNN: K-Nearest Neighbors",
    "LR: Logistic Regression",
    "ML: Machine Learning",
    "RF: Random Forest",
    "ROC: Receiver Operating Characteristic",
    "SD: Standard Deviation",
    "SHAP: SHapley Additive exPlanations",
    "SMOTE: Synthetic Minority Over-sampling Technique",
    "SVM: Support Vector Machine"]:
    p = doc.add_paragraph(line)
    p.paragraph_format.space_after = Pt(0)

# ================= DECLARATIONS =================
doc.add_heading("Declarations", level=1)

doc.add_heading("Ethics approval and consent to participate", level=2)
para("Not applicable. This study used a publicly available, fully de-identified dataset that "
     "contains no individual patient identifiers. No human participants were involved.")

doc.add_heading("Consent for publication", level=2)
para("Not applicable.")

doc.add_heading("Availability of data and materials", level=2)
para("The data file is available at "
     "https://www.kaggle.com/datasets/nehakatiyar/frankfurt-hospital-dataset-germany. The "
     "copy analyzed here holds 2,000 rows and has SHA-256 "
     "989bbe5127322666f7f3c08effb9bbe3268b87d1bb02c3407fc889cdd626a515; it matches the "
     "schema and size (62.06 kB) of the Kaggle file. Provenance is undocumented and should "
     "be checked before reuse. Audit and experiment scripts, per-seed results, and figure "
     "code are supplied as supplementary material and will be posted to a public repository.")

doc.add_heading("Competing interests", level=2)
para("The author declares no competing interests.")

doc.add_heading("Funding", level=2)
para("This research received no specific grant from any funding agency in the public, "
     "commercial, or not-for-profit sectors.")

doc.add_heading("Authors' contributions", level=2)
para("FD designed the study, performed the data audit and experiments, analyzed the results, "
     "and wrote the manuscript. The author read and approved the final manuscript.")

doc.add_heading("Acknowledgements", level=2)
para("The author thanks the providers of the dataset for making it publicly available on "
     "Kaggle.")

doc.add_heading("Authors' information", level=2)
para("Fengrui Dong is affiliated with the College of Information Science and Engineering, "
     "Shandong Agricultural University, Taian, Shandong, China.")

# ================= REFERENCES =================
doc.add_heading("References", level=1)
refs = [
    "Sun H, Saeedi P, Karuranga S, Pinkepank M, Ogurtsova K, Duncan BB, et al. IDF Diabetes "
    "Atlas: Global, regional and country-level diabetes prevalence estimates for 2021 and "
    "projections for 2045. Diabetes Res Clin Pract. 2022;183:109119. "
    "https://doi.org/10.1016/j.diabres.2021.109119",
    "Sadr H, Nazari M, Khodaverdian Z, Farzan R, Yousefzadeh-Chabok S, Ashoobi MT, et al. "
    "Unveiling the potential of artificial intelligence in revolutionizing disease diagnosis "
    "and prediction: a comprehensive review of machine learning and deep learning approaches. "
    "Eur J Med Res. 2025;30(1):418. https://doi.org/10.1186/s40001-025-02680-7",
    "Banerjee T, Pa\u00e7al \u0130. A systematic review of machine learning in heart disease "
    "prediction. Turk J Biol. 2025;49(5):600-34. https://doi.org/10.55730/1300-0152.2766",
    "Ahmed A, Khan J, Arsalan M, Ahmed K, Shahat AA, Alhalmi A, et al. Machine learning "
    "algorithm-based prediction of diabetes among female population using PIMA dataset. "
    "Healthcare. 2025;13(1):37. https://doi.org/10.3390/healthcare13010037",
    "Chang V, Bailey J, Xu QA, Sun Z. Pima Indians diabetes mellitus classification based on "
    "machine learning (ML) algorithms. Neural Comput Appl. 2023;35(22):16157-73. "
    "https://doi.org/10.1007/s00521-022-07049-z",
    "Joshi RD, Dhakal CK. Predicting type 2 diabetes using logistic regression and machine "
    "learning approaches. Int J Environ Res Public Health. 2021;18(14):7346. "
    "https://doi.org/10.3390/ijerph18147346",
    "Chawla NV, Bowyer KW, Hall LO, Kegelmeyer WP. SMOTE: synthetic minority over-sampling "
    "technique. J Artif Intell Res. 2002;16:321-57. https://doi.org/10.1613/jair.953",
    "Lundberg SM, Lee S-I. A unified approach to interpreting model predictions. Adv Neural "
    "Inf Process Syst. 2017;30:4765-74. https://doi.org/10.48550/arXiv.1705.07874",
    "Cox DR. The regression analysis of binary sequences. J R Stat Soc Series B. "
    "1958;20(2):215-32. https://doi.org/10.1111/j.2517-6161.1958.tb00292.x",
    "Quinlan JR. Induction of decision trees. Mach Learn. 1986;1(1):81-106. "
    "https://doi.org/10.1023/A:1022643204877",
    "Breiman L. Random forests. Mach Learn. 2001;45(1):5-32. "
    "https://doi.org/10.1023/A:1010933404324",
    "Cortes C, Vapnik V. Support-vector networks. Mach Learn. 1995;20(3):273-97. "
    "https://doi.org/10.1007/BF00994018",
    "Cover T, Hart P. Nearest neighbor pattern classification. IEEE Trans Inf Theory. "
    "1967;13(1):21-7. https://doi.org/10.1109/TIT.1967.1053964",
    "Chen T, Guestrin C. XGBoost: a scalable tree boosting system. In: Proceedings of the "
    "22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining. 2016. "
    "p. 785-94. https://doi.org/10.1145/2939672.2939785",
    "Ke G, Meng Q, Finley T, Wang T, Chen W, Ma W, et al. LightGBM: a highly efficient "
    "gradient boosting decision tree. Adv Neural Inf Process Syst. 2017;30:3146-54.",
    "Pedregosa F, Varoquaux G, Gramfort A, Michel V, Thirion B, Grisel O, et al. "
    "Scikit-learn: machine learning in Python. J Mach Learn Res. 2011;12:2825-30.",
    "Chandrasekaran P, Weiskirchen R. The role of obesity in type 2 diabetes mellitus: an "
    "overview. Int J Mol Sci. 2024;25(3):1882. https://doi.org/10.3390/ijms25031882",
    "Kapoor S, Narayanan A. Leakage and the reproducibility crisis in machine-learning-based "
    "science. Patterns. 2023;4(9):100804. https://doi.org/10.1016/j.patter.2023.100804",
    "Davis SE, Matheny ME, Balu S, Sendak MP. A framework for understanding label leakage in "
    "machine learning for health care. J Am Med Inform Assoc. 2024;31(1):274-80. "
    "https://doi.org/10.1093/jamia/ocad178",
    "Rosenbacke R, Melhus \u00c5, McKee M, Stuckler D. How explainable artificial intelligence "
    "can increase or decrease clinicians' trust in AI applications in health care: a "
    "systematic review. JMIR AI. 2024;3:e53207. https://doi.org/10.2196/53207",
]
for i, ref in enumerate(refs, 1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.first_line_indent = Cm(-0.8)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(f"[{i}] {ref}")
    r.font.size = Pt(10)

out_path = os.path.join(OUT, "LeakageBenchmark_Preprint.docx")
doc.save(out_path)
print("saved:", out_path)
