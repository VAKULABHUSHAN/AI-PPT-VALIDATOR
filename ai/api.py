"""OPTIONAL stand-alone HTTP service around the model (use it only if you prefer calling the AI part over HTTP
instead of importing predict.py). Run:  uvicorn api:app --port 8001
    POST /predict   multipart field `file` (.pptx/.ppt/.pdf, max 20 MB)  ->  JSON from predict_bytes()
    GET  /health    -> model status
"""
import threading
from fastapi import FastAPI, File, HTTPException, UploadFile
from predict import DEFAULT_MODEL, load_model, predict_bytes

MAX_BYTES = 20 * 1024 * 1024
app = FastAPI(title="PPT Validator AI service", version="1.0")
_one_at_a_time = threading.Semaphore(1)          # LibreOffice + OCR are heavy


@app.get("/health")
def health():
    b = load_model(DEFAULT_MODEL)
    return {"status": "ok", "model": b["algorithm"], "model_status": b["status"], "trained_at": b["trained_at"]}


@app.post("/predict")
def predict(file: UploadFile = File(...)):      # sync def -> runs in FastAPI's thread pool
    content = file.file.read(MAX_BYTES + 1)
    if len(content) > MAX_BYTES:
        raise HTTPException(413, "File exceeds 20 MB")
    try:
        with _one_at_a_time:
            return predict_bytes(content, file.filename or "upload")
    except ValueError as e:                      # bad extension / empty file
        raise HTTPException(400, str(e))
    except RuntimeError as e:                    # e.g. LibreOffice missing
        raise HTTPException(503, str(e))
    except Exception as e:                       # corrupt deck etc.
        raise HTTPException(422, f"Could not analyse file: {type(e).__name__}: {e}")
