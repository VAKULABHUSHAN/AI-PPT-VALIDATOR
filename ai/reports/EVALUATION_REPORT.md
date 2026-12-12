# AI PPT Analyser: Model Testing & Evaluation Report

**Status: PRELIMINARY.** Everything below was actually executed; every number is read from `reports/*.json|csv` produced by `ppt_ai/`.

## 1. Summary (read this first)

* A trained, tested model exists (`models/ppt_validator.pkl`, Ridge regression, 81 layout/text/visual/relevance features, trained on all 46 labelled decks).
* **It is only slightly better than predicting the average score.** Overall-score MAE under 5x4 repeated nested grouped CV on all 46 decks: **0.69** (model) vs **0.73** (always predict the mean). R² = 0.06, Spearman ρ = 0.29.
* Real (but modest) signal exists for **visuals, text_density and relevance**. For **structure, clarity and consistency no tested algorithm beat the mean baseline** in training-set CV, so by a rule fixed *before* looking at the test set, those three criteria return the training mean, flagged as such by `predict.py`.
* The labels are AI-generated, by one labeller, on a winners-heavy archive. The model therefore learns to imitate that labeller on mostly good decks; it is **not** validated against human judgement and **will not reliably detect poor decks** (see §8, a synthetic wall-of-text deck was not penalised).
* Use the output as rough guidance with the stated ±MAE band, not as a grade.

## 2. Data

* 46 labelled decks ({'pptx': 24, 'pdf': 21, 'ppt': 1}), 40 independent projects. Categories: {'SIH': 30, 'hackathon': 10, 'student': 6}.
* Excluded from scoring (reference only): academic seminar PDFs, SIH templates, playbook, syllabi, problem statements, rubric. The legacy `.ppt` was converted via LibreOffice and is included.
* Labels: `datasets/labels.csv` (six 1–10 integer criteria + `overall` = their mean, verified exact). Label means: structure 7.67, clarity 7.07, visuals 6.33, text_density 5.85, consistency 6.98, relevance 8.46. Label SDs: structure 0.92, clarity 1.02, visuals 1.69, text_density 1.65, consistency 1.36, relevance 0.81.
* **Label caveats.** (1) The rubric PDF itself states human-reviewed labels are required for reliable supervised training; these labels are AI-generated (the repository README still says “human evaluation labels”: please correct). (2) Single labeller → no inter-rater reliability estimate. (3) Criteria are strongly inter-correlated (structure–clarity Pearson r≈0.76), consistent with a halo effect, so the six targets are far from independent. (4) Almost all decks come from a winners' archive → few genuinely weak decks, a compressed score range (SDs 0.8–1.7).
* Grouping: decks of the same project/team share a `group` (VOCO×2, KnitKraft×2, Rockfall×2, Career-Mentor×2, LastHope-team×2, APP-PROJ-4×2) and are never split across train/test or CV folds.

## 3. Feature extraction (identical for training and prediction)

`ppt_ai/extract.py::extract_features(path)` is the only extractor. PPT/PPTX are rendered to PDF by LibreOffice, then every deck, PPTX or PDF, goes through the same PDF analysis: text layer (PyMuPDF) with Tesseract OCR for image-only pages (incl. rotation retry), font sizes normalised to a 540pt slide, fonts, titles, bullets, section keywords (problem/solution/technical/feasibility/impact/…), embedded images and vector drawings, and rendered-pixel statistics (ink/visual area outside text, colours, background and palette consistency across slides), plus TF-IDF similarity to SIH problem statements and the AI/APP/PPS syllabi (reference vectoriser fitted on those reference texts only, never on labels). 83 features are stored; 81 are model inputs (`pages_n_ocr_frac` and `n_pages_total` are diagnostics only).
**Parity test (`ppt_ai/parity_test.py`)**: all 46 decks were re-extracted through the `predict.py` code path with a fresh cache (LibreOffice and OCR re-run) and compared to `features/features.csv`: **0 mismatches out of 46×83 values (max abs difference 1.4e-14).**
Known measurement limits: OCR'd pages give approximate font sizes and no embedded-image/vector counts (imputed); pages whose text layer has ≥20 characters are not OCR'd, so screenshot-only slides are treated as visuals; LibreOffice rendering can differ slightly from PowerPoint; text inside images is invisible to text features.

## 4. Train/test split

Group-aware, stratified by source category (`StratifiedGroupKFold`), seed chosen from composition criteria declared in advance (`ppt_ai/split.py`), never from model results. **Train: 36 decks / 32 projects. Test: 10 decks / 8 projects** ({'SIH': 6, 'hackathon': 2, 'student': 2}). No group appears on both sides. The test set was used once, after selection and gating were frozen.

## 5. Algorithm comparison (nested grouped CV on the 36 training decks only)

Outer: 3 repeats × 4-fold `StratifiedGroupKFold`; inner: 3-fold `GroupKFold` grid search on mean MAE. Eleven configurations were compared, so some optimism in the winner is possible; the held-out test below is the unbiased check. Lower MAE is better. R² ≤ 0 means no better than predicting the mean.

| model | mean MAE (6 targets) | mean R² | overall MAE (mean of 6 preds) |
|---|---|---|---|
| ridge ← selected | 0.986 | 0.033 | 0.727 |
| ridge_domain | 0.992 | -0.035 | 0.725 |
| svr_rbf | 0.999 | -0.009 | 0.743 |
| extra_trees_domain | 1.002 | -0.050 | 0.749 |
| ridge_pertarget_all | 1.006 | -0.020 | 0.737 |
| elasticnet | 1.013 | -0.061 | 0.732 |
| random_forest | 1.016 | 0.003 | 0.766 |
| extra_trees | 1.017 | -0.001 | 0.775 |
| grad_boosting | 1.022 | -0.033 | 0.775 |
| pls | 1.030 | -0.076 | 0.791 |
| mean_baseline | 1.040 | -0.048 | 0.754 |

Per-criterion R² (nested CV):

| model | structure | clarity | visuals | text_density | consistency | relevance |
|---|---|---|---|---|---|---|
| ridge | -0.01 | -0.09 | 0.10 | 0.15 | -0.09 | 0.14 |
| ridge_domain | -0.25 | -0.05 | 0.01 | 0.07 | -0.20 | 0.22 |
| svr_rbf | -0.04 | -0.08 | -0.01 | 0.14 | -0.08 | 0.01 |
| extra_trees_domain | -0.38 | -0.09 | 0.30 | 0.02 | -0.20 | 0.06 |
| ridge_pertarget_all | -0.07 | -0.04 | -0.02 | 0.14 | -0.20 | 0.07 |
| elasticnet | -0.06 | -0.22 | 0.06 | 0.10 | -0.17 | -0.07 |
| random_forest | -0.05 | -0.03 | 0.08 | 0.13 | -0.12 | 0.00 |
| extra_trees | -0.09 | -0.05 | 0.11 | 0.18 | -0.15 | -0.01 |
| grad_boosting | -0.04 | -0.08 | 0.17 | 0.10 | -0.33 | -0.01 |
| pls | -0.23 | -0.08 | 0.12 | 0.18 | -0.29 | -0.16 |
| mean_baseline | -0.08 | -0.04 | -0.04 | -0.03 | -0.04 | -0.06 |

**Selection rule (fixed in advance):** lowest mean MAE across the six criteria, which gives **ridge** (alpha=100). **Reliability gate (fixed in advance):** a criterion uses the model only if its CV R² > 0.05 *and* its CV MAE beats the mean baseline → model used for **visuals, text_density, relevance**; training-mean fallback for **structure, clarity, consistency**.

## 6. Held-out test (10 decks, 8 independent projects, used once)

“Shipped” = the predictor `predict.py` uses (model where the gate passed, training mean otherwise). Bootstrap 95% CI resamples *projects*. Spearman is n/a where predictions are constant.

| criterion | MAE shipped [95% CI] | MAE mean-baseline | R² shipped | R² baseline | Spearman | within ±1 (shipped / base) |
|---|---|---|---|---|---|---|
| structure | 0.74 [0.42–1.10] | 0.74 | -0.03 | -0.03 | n/a | 0.7 / 0.7 |
| clarity | 0.71 [0.46–0.92] | 0.71 | -0.00 | -0.00 | n/a | 0.7 / 0.7 |
| visuals | 1.19 [0.77–1.57] | 1.57 | 0.35 | -0.00 | 0.41 | 0.4 / 0.4 |
| text_density | 0.90 [0.44–1.42] | 1.29 | -0.03 | -0.74 | 0.79 | 0.6 / 0.3 |
| consistency | 0.83 [0.51–1.04] | 0.83 | -0.11 | -0.11 | n/a | 0.5 / 0.5 |
| relevance | 0.76 [0.41–1.31] | 0.92 | -0.16 | -0.34 | 0.50 | 0.8 / 0.7 |
| overall | 0.54 [0.32–0.79] | 0.63 | 0.24 | -0.04 | 0.27 | 0.9 / 0.7 |

**Interpretation.** With 10 decks, R² and Spearman are extremely noisy (one deck can swing them); CIs are wide and overlap the baseline for most rows. The test decks are also less variable than the full set, which flatters absolute MAE (test overall MAE is lower than the 46-deck CV MAE). On this test set the *raw* model was numerically better than the mean for structure/clarity, but I deliberately did **not** change the gate after seeing it: 10 decks cannot overturn the training-CV decision, and the 46-deck CV below disagrees for clarity. Treat structure's status as borderline.

## 7. Supplementary: repeated nested grouped CV on all 46 decks (post-hoc; includes the test decks)

| criterion | MAE shipped | MAE baseline | MAE raw model | RMSE shipped | R² shipped | R² raw | Spearman shipped | within ±1 shipped / base |
|---|---|---|---|---|---|---|---|---|
| structure | 0.75 | 0.75 | 0.66 | 0.93 | -0.05 | 0.15 | -0.22 | 0.74 / 0.74 |
| clarity | 0.80 | 0.80 | 0.79 | 1.03 | -0.05 | -0.05 | -0.23 | 0.60 / 0.60 |
| visuals | 1.23 | 1.42 | 1.23 | 1.54 | 0.15 | 0.15 | 0.32 | 0.48 / 0.43 |
| text_density | 1.17 | 1.43 | 1.17 | 1.44 | 0.22 | 0.22 | 0.54 | 0.48 / 0.34 |
| consistency | 1.10 | 1.10 | 1.10 | 1.36 | -0.03 | -0.02 | -0.14 | 0.50 / 0.50 |
| relevance | 0.61 | 0.70 | 0.61 | 0.79 | 0.04 | 0.04 | 0.32 | 0.86 / 0.85 |
| overall | 0.69 | 0.73 | 0.70 | 0.87 | 0.06 | 0.08 | 0.29 | 0.73 / 0.67 |

These MAEs are what `predict.py` prints as “±” for each criterion. Realistic expectation: about **±0.7 on the overall score, ±1.1–1.2 on visuals/text_density**; for the overall score that is only a 5% reduction in error versus guessing the average.

## 8. Pipeline test on unseen files (`predict.py`)

Run from a different working directory on: an unlabelled SIH template (.pptx), an unlabelled seminar PDF, a scanned PDF (OCR path), and two synthetic decks I generated (the legacy `.ppt` path is covered by the parity test in §3); error cases (.txt, corrupt PDF, missing file) exit with a clear message and status 1.
* **Works end-to-end** and outputs all six scores + overall with expected error and the source of each score.
* **Failure found:** a synthetic wall-of-text deck (six slides of 11pt paragraphs, six different fonts) scored text_density ≈ 6.96, about the same as a clean synthetic deck (6.88), and relevance 8.94. The model has not learned a monotone penalty for over-dense or inconsistent decks because the training set contains almost no such examples. The out-of-distribution warning (14 features beyond 4 SD) did fire. This is a data limitation, not something more tuning on 46 decks will fix.

## 9. Limitations (honest list)

* **n = 46 decks (40 projects), 81 features.** Estimates have wide uncertainty; algorithm differences of ~0.03 MAE are not meaningful.
* **Labels are AI-generated by a single labeller** and unvalidated against humans; the model imitates that labeller, not ground truth.
* **Winners-heavy, narrow range** (overall 5.3–8.8). Predictions regress toward ~7; weak decks will be over-scored.
* **Three of six criteria have no demonstrated skill** and return the training mean; clarity/structure depend on meaning that layout statistics cannot capture.
* **Relevance** is TF-IDF similarity to SIH26 problem statements (the decks are SIH 2020–2025) and syllabi, so only a weak proxy.
* **Format effects:** scanned PDFs lose some text (text inside images) and have approximate font/vector features; PPTX is rendered by LibreOffice.
* **Selection optimism:** eleven configurations were compared; the held-out test has only 8 independent projects.
* Output is bounded to 1–10 and is not calibrated for decks far from the training distribution (flagged by a warning).

## 10. What would make this reliable

1. 150–300+ decks scored by **humans** (ideally 2 raters, report agreement), *including* weak/student decks and deliberately bad examples.
2. Keep the same extractor and re-run `./run_pipeline.sh`; the gate will switch criteria to the model automatically when CV shows skill.
3. Add slide-image embeddings (e.g. CLIP) for visuals/consistency and text embeddings for clarity/relevance once there is enough data.
4. Combine with transparent rule-based checks (font <12pt, >120 words/slide, missing title) as guard rails for obviously poor decks.

## 11. Reproduce

```bash
pip install -r requirements.txt   # + system: libreoffice, tesseract-ocr
./run_pipeline.sh
python predict.py path/to/deck.pptx
```