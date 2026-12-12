"""Shared configuration. Training and prediction import the SAME constants."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATASETS = ROOT / "datasets"
FEATURES_DIR = ROOT / "features"
MODELS_DIR = ROOT / "models"
REPORTS_DIR = ROOT / "reports"
CACHE_DIR = ROOT / "cache"

TARGETS = ["structure", "clarity", "visuals", "text_density", "consistency", "relevance"]
OVERALL = "overall"

FEATURE_VERSION = "1.0"
MAX_PAGES = 25          # pages analysed per deck (extra pages are ignored, n_pages_total still recorded)
PIXEL_W = 480           # render width for pixel statistics
OCR_W = 1600            # render width for OCR
MIN_TEXT_CHARS_FOR_TEXT_LAYER = 20   # below this a page is treated as image-only -> OCR
SLIDE_H_PT = 540.0      # all font sizes are normalised to a 540pt-high slide (16:9 @ 960x540)
