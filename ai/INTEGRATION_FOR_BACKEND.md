# Hand-off note: using the AI part from the backend

The AI part lives in this folder (put it in the repo as `ai/`). The Python package is called `ppt_ai` (it was
renamed from `src` so it cannot clash with the frontend's `src/` folder). Nothing in the backend has to be edited
to *contain* it; these are the things the backend side needs for the model to run.

## 1. Environment
```bash
sudo apt install libreoffice-impress tesseract-ocr     # LibreOffice renders PPT/PPTX; Tesseract OCRs scanned PDFs
pip install -r ai/requirements.txt                      # keep scikit-learn==1.9.1 (the .pkl was built with it)
```
No LibreOffice => PPT/PPTX calls raise `RuntimeError`; PDFs still work.

## 2. The model needs the real file, not the extracted text
The model measures fonts, layout and rendered visuals, so it cannot score the text-only JSON that the current
extract step stores. The backend must hand it the uploaded bytes (or a saved file path).

## 3. Call it (either style)
```python
import sys; sys.path.insert(0, "ai")                    # or run from inside ai/
from predict import predict_bytes
result = predict_bytes(content, file.filename)          # `content` = the uploaded bytes, e.g. from await file.read()
```
`result` is a plain JSON-serialisable dict:
```json
{"file": "deck.pptx",
 "scores": {"structure": 7.67, "clarity": 7.07, "visuals": 4.76, "text_density": 6.88, "consistency": 6.98, "relevance": 8.23},
 "overall": 6.93, "expected_abs_error_overall": 0.69,
 "details": {"visuals": {"score": 4.76, "source": "model", "expected_abs_error": 1.23, "raw_model_output": 4.76}, "...": {}},
 "warnings": ["Preliminary model trained on 46 AI-labelled decks; ..."],
 "model_status": "PRELIMINARY ...", "model_algorithm": "ridge"}
```
Or, with no imports: `uvicorn api:app --port 8001` inside `ai/` and `POST /predict` (multipart field `file`).

## 4. Errors to map to HTTP codes
| Exception | Meaning | Suggested HTTP |
|---|---|---|
| `ValueError` | empty / wrong type / corrupt file (checked by file signature) | 400 |
| `RuntimeError` | LibreOffice missing / conversion failed | 503 |
| `fitz.FileDataError` or other `Exception` | unreadable deck | 422 |
(`api.py` already does exactly this mapping.)

## 5. Behaviour to know about
* **Slow:** ~2-60 s per deck (LibreOffice + OCR) -> run in a background task / thread pool, show a spinner. The model is loaded once per process.
* **One at a time:** LibreOffice + OCR are heavy; limit concurrency (api.py uses 1).
* **Scales:** all scores are 1-10, `overall` = mean of the six. If a DB column expects 0-100, store `round(overall*10)`.
* **Display honestly:** show `+/- expected_abs_error` per criterion. When `details[c].source` is not `"model"`
  (currently structure, clarity, consistency) the value is just the training average, identical for every deck - label it
  "average, not measured". Label the whole feature "Preliminary": it did not penalise a deliberately bad test deck.
