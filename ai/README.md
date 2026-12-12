# AI PPT Analyser

Predicts six presentation-quality criteria (**structure, clarity, visuals, text_density, consistency, relevance**, each 1–10) and an **overall** score (their mean) for a `.pptx`, `.ppt` or `.pdf` deck.

> **Status: PRELIMINARY model.** Trained on 46 AI-labelled decks. It is only modestly better than predicting the average, and 3 of 6 criteria currently fall back to the training mean because no model showed skill for them. Read `reports/EVALUATION_REPORT.md` before relying on any score.

## Quick start

```bash
# 1. system packages (not pip)
sudo apt install libreoffice-impress tesseract-ocr      # LibreOffice reads PPT/PPTX; Tesseract OCRs scanned PDFs
# 2. python packages (Python 3.12 tested; keep scikit-learn pinned, the .pkl was built with it)
pip install -r requirements.txt
# 3. score a deck
python predict.py path/to/deck.pptx
python predict.py path/to/deck.pdf --json
```

Example output:

```
File: deck.pptx
criterion       score   +/- (CV MAE)  source
structure        7.67   0.75          training-mean fallback (model has no demonstrated skill)
clarity          7.07   0.80          training-mean fallback (model has no demonstrated skill)
visuals          6.48   1.23          model
text_density     7.83   1.17          model
consistency      6.98   1.10          training-mean fallback (model has no demonstrated skill)
relevance        8.55   0.61          model
OVERALL          7.43   0.69          mean of the six criteria
```

## Use it from your application

Three ways, pick one (details for the backend developer: `INTEGRATION_FOR_BACKEND.md`):

```python
# A) import it (path or in-memory upload); run from this folder or add this folder to sys.path
from predict import predict_file, predict_bytes
res = predict_file("uploads/deck.pptx")
res = predict_bytes(upload_bytes, "deck.pptx")      # .pptx / .ppt / .pdf
res["scores"]      # {'structure': 7.67, ..., 'relevance': 8.23}
res["overall"]     # 6.93  (1-10)
res["details"]     # per criterion: score, source ("model" | "training-mean fallback..."), expected_abs_error
res["warnings"]    # OCR used, pages truncated, out-of-distribution deck, preliminary notice
# invalid input raises ValueError (corrupt / wrong type / empty); missing LibreOffice raises RuntimeError
```
```bash
# B) command line
python predict.py deck.pptx --json
# C) optional stand-alone HTTP service (no import needed)
pip install -r requirements-api.txt && uvicorn api:app --port 8001
curl -F "file=@deck.pptx" http://localhost:8001/predict
```

`models/ppt_validator.pkl` is a plain `pickle` dict (sklearn `Pipeline` + metadata, no custom classes). `models/reference.pkl` (TF-IDF reference for the relevance features) **must stay in the same folder**. Always create features with `ppt_ai.extract.extract_features` (that is what `predict_file` does); never re-implement it. Only load `.pkl` files you built yourself.

## Repository layout

```
datasets/            your data (labels.csv, presentations, syllabus, problem statements)   [not included in the model package]
ppt_ai/config.py        constants shared by training and prediction
ppt_ai/convert.py       PPT/PPTX -> PDF (LibreOffice)
ppt_ai/extract.py       THE feature extractor (used for both training and prediction)
ppt_ai/build_reference.py  TF-IDF reference corpus -> models/reference.pkl
ppt_ai/build_dataset.py    labels + features -> features/features.csv (+ project groups)
ppt_ai/split.py            grouped train/test split -> features/split.csv
ppt_ai/models.py           candidate algorithms
ppt_ai/select_model.py     nested grouped cross-validation / model comparison
ppt_ai/train.py            final fit, held-out test, pickle export
ppt_ai/parity_test.py      proves train-time and predict-time features are identical
ppt_ai/make_report.py      writes reports/EVALUATION_REPORT.md
features/            features.csv (46 decks x 83 features + labels + groups), split.csv, per_file/ (cache)
models/              ppt_validator.pkl, reference.pkl
reports/             EVALUATION_REPORT.md, cv_results.json, final_metrics.json, model_comparison.csv, test_predictions.csv
predict.py           CLI + importable predict_file() / predict_bytes()
api.py               OPTIONAL stand-alone FastAPI service (POST /predict)
INTEGRATION_FOR_BACKEND.md  hand-off note for the backend developer
run_pipeline.sh      rebuilds everything from datasets/
```

## Retrain / add more labelled decks

1. Add decks under `datasets/` and rows to `datasets/labels.csv` (same columns; filenames must be unique).
2. If a new deck belongs to an existing project, extend `project_group()` in `ppt_ai/build_dataset.py` so related decks stay together.
3. `./run_pipeline.sh` (≈ 6–8 min on 1 CPU). The reliability gate re-decides per criterion whether the model beats the mean baseline.

## Results in one paragraph

Held-out test (10 decks / 8 projects) overall MAE 0.54 vs 0.63 for the mean baseline; repeated nested grouped CV on all 46 decks gives overall MAE 0.69 vs 0.73 (R² 0.06). Visuals and text_density show modest signal (R² 0.15–0.22), relevance weaker (0.04). Structure, clarity, consistency: no skill over the mean. A synthetic wall-of-text deck was **not** penalised, so do not use this to catch poor decks yet. See the report for all metrics, CIs and limitations.

## Dataset notes (original)

Categories: student projects, hackathon decks, Smart India Hackathon (SIH) decks, SIH templates, academic seminars. Supporting resources: AI/APP/PPS syllabus PDFs, SIH problem statements (CSV/JSON), labels, source metadata, rubric. Each criterion is scored 1–10. **Note:** the current labels are AI-generated, not human-reviewed as the rubric requires.
