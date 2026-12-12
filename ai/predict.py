#!/usr/bin/env python3
"""
Score a presentation (.pptx / .ppt / .pdf) with the trained AI-PPT-Analyser model.

CLI:
    python predict.py path/to/deck.pptx
    python predict.py path/to/deck.pdf --json
    python predict.py deck.pptx --raw          # also show the raw model output for every criterion

Python:
    from predict import predict_file, predict_bytes
    result = predict_file("deck.pptx")                      # from a path
    result = predict_bytes(upload_bytes, "deck.pptx")       # from an in-memory upload
    # result = {file, scores{6}, overall, expected_abs_error_overall, details{per criterion}, warnings[], model_status, model_algorithm}

Feature extraction is the SAME function used for training (ppt_ai.extract.extract_features).
PPT/PPTX files need LibreOffice (`soffice`) installed; PDFs do not. Scanned PDFs need `tesseract`.
"""
from __future__ import annotations

import argparse
import json
import pickle
import sys
import tempfile
import warnings
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
warnings.filterwarnings("ignore")

from ppt_ai import config as C  # noqa: E402
from ppt_ai.extract import extract_features, load_reference  # noqa: E402

DEFAULT_MODEL = ROOT / "models" / "ppt_validator.pkl"
_BUNDLE = {}


def load_model(path=DEFAULT_MODEL):
    path = str(Path(path).resolve())
    if path not in _BUNDLE:
        with open(path, "rb") as f:
            b = pickle.load(f)
        import sklearn
        if b.get("sklearn_version") != sklearn.__version__:
            warnings.warn(f"Model trained with scikit-learn {b.get('sklearn_version')} but {sklearn.__version__} is installed; "
                          f"install the version in requirements.txt for guaranteed identical results.")
        if b.get("feature_version") != C.FEATURE_VERSION:
            raise RuntimeError(f"Feature version mismatch: model={b.get('feature_version')} code={C.FEATURE_VERSION}")
        _BUNDLE[path] = b
    return _BUNDLE[path]


def _check_signature(path: Path):
    """Reject files whose content does not match their extension (LibreOffice would otherwise happily
    'render' arbitrary text and we would score garbage)."""
    import zipfile
    ext = path.suffix.lower()
    with open(path, "rb") as f:
        head = f.read(8)
    if ext == ".pdf":
        ok = head.startswith(b"%PDF")
    elif ext == ".pptx":
        try:
            with zipfile.ZipFile(path) as z:
                ok = "ppt/presentation.xml" in z.namelist()
        except zipfile.BadZipFile:
            ok = False
    else:  # legacy .ppt = OLE2 compound file
        ok = head.startswith(b"\xd0\xcf\x11\xe0")
    if not ok:
        raise ValueError(f"'{path.name}' is not a valid {ext.lstrip('.').upper()} file (corrupt, empty or wrong format).")


def predict_file(path, model_path=DEFAULT_MODEL, include_features=False):
    """Return dict(scores, overall, details, warnings, status[, features]) for one deck."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(path)
    if path.suffix.lower() not in (".pptx", ".ppt", ".pdf"):
        raise ValueError(f"Unsupported file type '{path.suffix}'. Use .pptx, .ppt or .pdf")
    _check_signature(path)
    b = load_model(model_path)
    ref = load_reference(Path(model_path).resolve().parent / "reference.pkl")
    with tempfile.TemporaryDirectory() as tmp:                     # temp cache -> nothing is left behind
        feats = extract_features(path, cache_dir=tmp, ref=ref)
    x = np.array([[feats.get(n, np.nan) for n in b["feature_names"]]], float)
    raw = b["model"].predict(x).reshape(-1)
    lo, hi = 1.0, 10.0

    scores, details = {}, {}
    for j, t in enumerate(b["targets"]):
        use_model = b["reliable"][t]
        val = float(np.clip(raw[j] if use_model else b["fallback_mean"][t], lo, hi))
        scores[t] = round(val, 2)
        details[t] = dict(score=scores[t], source="model" if use_model else "training-mean fallback (model has no demonstrated skill)",
                          expected_abs_error=round(b["expected_mae"][t], 2), raw_model_output=round(float(np.clip(raw[j], lo, hi)), 2))
    overall = round(float(np.mean(list(scores.values()))), 2)

    notes = []
    if feats["n_pages_total"] > b["max_pages"]:
        notes.append(f"Deck has {int(feats['n_pages_total'])} pages; only the first {b['max_pages']} were analysed.")
    if feats["pages_n_ocr_frac"] > 0:
        notes.append(f"{feats['pages_n_ocr_frac']:.0%} of pages had no text layer and were read by OCR (font/vector features are approximate).")
    ood = [n for n in b["feature_names"] if not np.isnan(feats.get(n, np.nan)) and b["feature_ref_std"][n] > 0
           and abs(feats[n] - b["feature_ref_mean"][n]) / b["feature_ref_std"][n] > 4]
    if len(ood) >= 3:
        notes.append(f"Unusual deck (far outside the training range on {len(ood)} features, e.g. {', '.join(ood[:3])}); treat scores with extra caution.")
    notes.append("Preliminary model trained on 46 AI-labelled decks; scores are rough guidance, not a verdict.")
    out = dict(file=path.name, scores=scores, overall=overall, expected_abs_error_overall=round(b["expected_mae"]["overall"], 2),
               details=details, warnings=notes, model_status=b["status"], model_algorithm=b["algorithm"])
    if include_features:
        out["features"] = feats
    return out


def predict_bytes(content: bytes, filename: str, model_path=DEFAULT_MODEL, include_features=False):
    """Same as predict_file, for an upload held in memory. `filename` only supplies the extension (.pptx/.ppt/.pdf)."""
    suffix = Path(filename).suffix.lower()
    if suffix not in (".pptx", ".ppt", ".pdf"):
        raise ValueError(f"Unsupported file type '{suffix}'. Use .pptx, .ppt or .pdf")
    if not content:
        raise ValueError("File is empty")
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / f"upload{suffix}"
        p.write_bytes(content)
        try:
            res = predict_file(p, model_path, include_features)
        except ValueError as e:                      # show the user's filename, not our temp name
            raise ValueError(str(e).replace(p.name, Path(filename).name)) from None
    res["file"] = Path(filename).name
    return res


def _print(res, raw=False):
    print(f"\nFile: {res['file']}")
    print(f"{'criterion':14s}{'score':>7s}   {'+/- (CV MAE)':13s} source")
    for t, d in res["details"].items():
        extra = f"   [raw model: {d['raw_model_output']}]" if raw and d["source"] != "model" else ""
        print(f"{t:14s}{d['score']:7.2f}   {d['expected_abs_error']:<13.2f} {d['source']}{extra}")
    print(f"{'OVERALL':14s}{res['overall']:7.2f}   {res['expected_abs_error_overall']:<13.2f} mean of the six criteria")
    for w in res["warnings"]:
        print("  !", w)


def main():
    ap = argparse.ArgumentParser(description="Predict presentation quality scores (1-10) for a PPTX/PPT/PDF.")
    ap.add_argument("file"); ap.add_argument("--model", default=str(DEFAULT_MODEL))
    ap.add_argument("--json", action="store_true", help="print machine-readable JSON"); ap.add_argument("--raw", action="store_true")
    a = ap.parse_args()
    try:
        res = predict_file(a.file, a.model)
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr); sys.exit(1)
    print(json.dumps(res, indent=2)) if a.json else _print(res, a.raw)


if __name__ == "__main__":
    main()
