"""
Feature extraction for the AI PPT Analyser.

ONE code path is used for training and for prediction:

    extract_features(path)  ->  OrderedDict[str, float]

* PPT/PPTX are rendered to PDF with LibreOffice (ppt_ai/convert.py); PDFs are used directly.
* Every PDF page is analysed identically:
    - text layer via PyMuPDF; if a page has (almost) no text layer it is OCR'd with Tesseract
    - rendered pixels (background, ink coverage, colours, visual area outside text)
* All sizes are normalised to a 540pt-high slide so 1920x1080 and 992x546 decks are comparable.

Features that cannot be measured for image-only (OCR) pages (font family, embedded vector
drawings, embedded image counts) are returned as NaN and imputed inside the model pipeline.
"""
from __future__ import annotations

import io
import math
import re
import warnings
from collections import Counter, OrderedDict
from pathlib import Path

import numpy as np

warnings.filterwarnings("ignore")
import pymupdf as fitz  # noqa: E402

from . import config as C  # noqa: E402
from .convert import to_pdf  # noqa: E402

NAN = float("nan")

# ----------------------------------------------------------------------------- vocab
SECTION_PATTERNS = OrderedDict([
    ("problem",      r"problem|challenge|pain point|gap|issue"),
    ("solution",     r"solution|proposed|approach|our idea|idea"),
    ("technical",    r"technical|architecture|methodology|framework|pipeline|workflow|system design|tech stack|technology"),
    ("feasibility",  r"feasib|viab|scalab|deploy|implementation"),
    ("impact",       r"impact|benefit|outcome|social|economic|stakeholder"),
    ("innovation",   r"innovat|unique|novel|usp|differentiat|competitive"),
    ("research",     r"research|reference|bibliograph|literature|source|study|survey"),
    ("team",         r"\bteam\b|members|mentor|contributors|presented by|team leader"),
    ("results",      r"result|accuracy|performance|evaluation|metric|demo|prototype|dashboard|screenshot"),
    ("future",       r"future|roadmap|next step|scope|vision|expansion"),
    ("intro",        r"introduction|overview|abstract|objective|background|motivation|aim"),
    ("conclusion",   r"conclusion|summary|thank|q\s*&\s*a|questions|contact|takeaway"),
])
SECTION_RES = {k: re.compile(v, re.I) for k, v in SECTION_PATTERNS.items()}
CLOSING_RE = re.compile(r"thank|conclusion|q\s*&\s*a|questions|summary|references|future scope|contact", re.I)
TECH_TERMS = set("""ai ml machine learning deep neural model models dataset data api database backend frontend cloud
server python tensorflow pytorch nlp cnn lstm transformer llm blockchain iot sensor sensors cv opencv react flask django
node mongodb sql firebase aws azure docker kubernetes rest algorithm accuracy precision recall prediction classification
detection analytics dashboard mobile android app web platform real-time realtime gps gis satellite encryption authentication
security chatbot ocr embedding vector regression clustering automation pipeline microservice architecture""".split())
BULLET_RE = re.compile(r"^\s*([\u2022\u25cf\u25aa\u25a0\u25ba\u27a2\u27a4\u2713\u2714\u2012\u2013\u2014\-\*\u00b7o]|\d{1,2}[\.\)])\s+")
URL_RE = re.compile(r"https?://|www\.|github\.com|\.com\b|\.in\b|\.org\b", re.I)
NUM_RE = re.compile(r"\d+(?:[\.,]\d+)?\s?%?")
WORD_RE = re.compile(r"[A-Za-z][A-Za-z\-']+")


def _norm_font(name: str) -> str:
    name = re.sub(r"^[A-Z]{6}\+", "", name or "")
    name = re.sub(r"[-,_ ]?(Bold|Italic|Oblique|Regular|Light|Medium|Semibold|SemiBold|Black|Heavy|Narrow|MT|PS|BoldItalic|Cond\w*)\b.*$", "", name, flags=re.I)
    return name.lower().strip() or "unknown"


# ----------------------------------------------------------------------------- OCR
def _ocr_page(page, W, H):
    """OCR an image-only page. Returns (lines, n_words) where lines = list of dicts in page-relative coords."""
    import pytesseract
    from PIL import Image

    scale = C.OCR_W / W
    pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), colorspace=fitz.csGRAY, alpha=False)
    img = Image.frombytes("L", (pix.width, pix.height), pix.samples)

    def run(im):
        d = pytesseract.image_to_data(im, lang="eng", config="--psm 3", output_type=pytesseract.Output.DICT)
        confs = [float(c) for c, t in zip(d["conf"], d["text"]) if str(t).strip() and float(c) >= 0]
        return d, (float(np.mean(confs)) if confs else 0.0), len(confs)

    d, conf, nw = run(img)
    if conf < 55 or nw < 15:  # possibly rotated page -> try orientation detection
        try:
            osd = pytesseract.image_to_osd(img, config="--psm 0")
            m = re.search(r"Rotate: (\d+)", osd)
            rot = int(m.group(1)) if m else 0
            if rot:
                img2 = img.rotate(-rot, expand=True)
                d2, conf2, nw2 = run(img2)
                if conf2 > conf and nw2 >= nw:
                    d, conf, nw, img = d2, conf2, nw2, img2
        except Exception:
            pass
    iw, ih = img.size
    lines = {}
    for i, t in enumerate(d["text"]):
        t = str(t).strip()
        if not t or float(d["conf"][i]) < 35:
            continue
        key = (d["block_num"][i], d["par_num"][i], d["line_num"][i])
        L, T, w, h = d["left"][i], d["top"][i], d["width"][i], d["height"][i]
        ln = lines.setdefault(key, {"words": [], "x0": 1e9, "y0": 1e9, "x1": 0, "y1": 0, "hs": []})
        ln["words"].append(t)
        ln["x0"], ln["y0"] = min(ln["x0"], L), min(ln["y0"], T)
        ln["x1"], ln["y1"] = max(ln["x1"], L + w), max(ln["y1"], T + h)
        ln["hs"].append(h)
    out = []
    for ln in lines.values():
        text = " ".join(ln["words"])
        # word-box height ~ font size (px) -> pt on a 540pt-high slide
        size = float(np.median(ln["hs"])) / ih * C.SLIDE_H_PT
        out.append(dict(text=text, size=size, x0=ln["x0"] / iw, x1=ln["x1"] / iw,
                        y0=ln["y0"] / ih, y1=ln["y1"] / ih, nchars=len(text)))
    return out


# ----------------------------------------------------------------------------- per page
def _text_layer_page(page, W, H):
    d = page.get_text("dict")
    lines, fonts = [], Counter()
    for b in d.get("blocks", []):
        if b.get("type") != 0:
            continue
        for ln in b.get("lines", []):
            spans = [s for s in ln["spans"] if s["text"].strip()]
            if not spans:
                continue
            text = "".join(s["text"] for s in spans).strip()
            nch = sum(len(s["text"].strip()) for s in spans)
            size = sum(s["size"] * len(s["text"].strip()) for s in spans) / max(nch, 1)
            for s in spans:
                fonts[_norm_font(s["font"])] += len(s["text"].strip())
            x0, y0, x1, y1 = ln["bbox"]
            lines.append(dict(text=text, size=size / H * C.SLIDE_H_PT, x0=x0 / W, x1=x1 / W,
                              y0=y0 / H, y1=y1 / H, nchars=nch))
    return lines, fonts


def _pixel_stats(page, W, H, boxes):
    scale = C.PIXEL_W / W
    pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), colorspace=fitz.csRGB, alpha=False)
    a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3).astype(np.int16)
    h, w, _ = a.shape
    q = (a >> 4)
    key = (q[..., 0] << 8) | (q[..., 1] << 4) | q[..., 2]
    vals, cnts = np.unique(key, return_counts=True)
    bg_key = vals[np.argmax(cnts)]
    bg = a[key == bg_key].mean(axis=0)
    bg_frac = float(cnts.max() / key.size)
    diff = np.abs(a - bg).max(axis=2)
    ink = diff > 28
    tmask = np.zeros_like(ink)
    for (x0, y0, x1, y1) in boxes:
        tmask[max(int(y0 * h) - 1, 0):min(int(y1 * h) + 2, h), max(int(x0 * w) - 1, 0):min(int(x1 * w) + 2, w)] = True
    visual = ink & ~tmask
    mx, mn = a.max(axis=2), a.min(axis=2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    sat_ink = float(sat[ink].mean()) if ink.any() else 0.0
    # 4-level-per-channel palette histogram (64 bins)
    q2 = (a // 64)
    k2 = (q2[..., 0] * 16 + q2[..., 1] * 4 + q2[..., 2]).ravel()
    hist = np.bincount(k2, minlength=64).astype(float)
    hist /= hist.sum()
    # empty-cell fraction on 16x9 grid & ink centroid
    gh, gw = 9, 16
    cells = [ink[i * h // gh:(i + 1) * h // gh, j * w // gw:(j + 1) * w // gw].mean() for i in range(gh) for j in range(gw)]
    empty_cells = float(np.mean(np.array(cells) < 0.01))
    ys, xs = np.nonzero(ink)
    cx = float(xs.mean() / w) if xs.size else 0.5
    cy = float(ys.mean() / h) if ys.size else 0.5
    luma = float(0.299 * bg[0] + 0.587 * bg[1] + 0.114 * bg[2])
    return dict(bg_luma=luma / 255, bg_frac=bg_frac, ink=float(ink.mean()), visual=float(visual.mean()),
                sat_ink=sat_ink, n_colors=int((hist > 0.02).sum()), empty_cells=empty_cells,
                cx=cx, cy=cy, hist=hist, bg_rgb=bg / 255.0, visual_cells=float(np.mean([visual[i*h//gh:(i+1)*h//gh, j*w//gw:(j+1)*w//gw].mean() > 0.05 for i in range(gh) for j in range(gw)])))


def _analyse_page(page):
    W, H = page.rect.width, page.rect.height
    lines, fonts = _text_layer_page(page, W, H)
    nchars = sum(l["nchars"] for l in lines)
    ocr = False
    if nchars < C.MIN_TEXT_CHARS_FOR_TEXT_LAYER:
        ocr_lines = _ocr_page(page, W, H)
        if sum(l["nchars"] for l in ocr_lines) > nchars:
            lines, fonts, ocr = ocr_lines, Counter(), True
    boxes = [(l["x0"], l["y0"], l["x1"], l["y1"]) for l in lines]
    px = _pixel_stats(page, W, H, boxes)
    if ocr:
        n_img, img_cov, n_draw = NAN, NAN, NAN
    else:
        n_img, img_cov = 0, 0.0
        for info in page.get_image_info():
            x0, y0, x1, y1 = info["bbox"]
            cov = max(0.0, min(x1, W) - max(x0, 0)) * max(0.0, min(y1, H) - max(y0, 0)) / (W * H)
            if cov < 0.9:        # ignore full-page background images
                n_img += 1
                img_cov += cov
        try:
            n_draw = len(page.get_drawings())
        except Exception:
            n_draw = 0
    text = "\n".join(l["text"] for l in lines)
    return dict(lines=lines, fonts=fonts, text=text, ocr=ocr, px=px, n_img=n_img, img_cov=img_cov, n_draw=n_draw,
                words=len(WORD_RE.findall(text)))


# ----------------------------------------------------------------------------- aggregation
def _stat(x, fn, default=0.0):
    x = [v for v in x if v is not None and not (isinstance(v, float) and math.isnan(v))]
    return float(fn(x)) if x else default


def aggregate(pages, n_total, ref=None):
    F = OrderedDict()
    n = len(pages)
    F["n_pages_total"] = float(n_total)
    F["n_pages"] = float(n)
    F["pages_n_ocr_frac"] = float(np.mean([p["ocr"] for p in pages]))   # diagnostic only (not a model input)

    words = np.array([p["words"] for p in pages], float)
    F["wpp_mean"] = words.mean(); F["wpp_median"] = np.median(words); F["wpp_std"] = words.std()
    F["wpp_max"] = words.max(); F["wpp_min"] = words.min()
    F["wpp_cv"] = words.std() / max(words.mean(), 1)
    F["frac_pages_dense_gt100"] = (words > 100).mean()
    F["frac_pages_dense_gt150"] = (words > 150).mean()
    F["frac_pages_sparse_lt15"] = (words < 15).mean()
    F["wpp_dev_from_45"] = np.abs(words - 45).mean()   # text_density is non-monotonic: appropriate amount is best
    F["words_total"] = words.sum()

    # font size distribution (char-weighted, pt on 540pt-high slide)
    sizes, wts = [], []
    for p in pages:
        for l in p["lines"]:
            sizes.append(l["size"]); wts.append(max(l["nchars"], 1))
    sizes, wts = np.array(sizes or [0.0]), np.array(wts or [1.0], float)
    order = np.argsort(sizes); cs = np.cumsum(wts[order]) / wts.sum()
    q = lambda p_: float(sizes[order][np.searchsorted(cs, p_)] if len(sizes) else 0)
    F["font_p10"], F["font_median"], F["font_p90"] = q(0.10), q(0.5), min(q(0.9), 200)
    F["font_mean_w"] = float((sizes * wts).sum() / wts.sum())
    F["frac_chars_tiny_lt10"] = float(wts[sizes < 10].sum() / wts.sum())
    F["frac_chars_small_lt14"] = float(wts[sizes < 14].sum() / wts.sum())
    F["font_size_cv"] = float(np.sqrt(np.cov(sizes, aweights=wts)) / max(F["font_mean_w"], 1e-6)) if len(sizes) > 1 else 0.0
    F["n_distinct_sizes"] = float(len(set(np.round(sizes / 2).astype(int))))

    # font families (text-layer pages only)
    fonts = Counter()
    for p in pages:
        fonts.update(p["fonts"])
    tot = sum(fonts.values())
    if tot:
        F["n_font_families"] = float(sum(1 for v in fonts.values() if v / tot > 0.02))
        F["top_font_share"] = fonts.most_common(1)[0][1] / tot
    else:
        F["n_font_families"], F["top_font_share"] = NAN, NAN

    # titles
    tsz, ty, tx, ttxt, no_title = [], [], [], [], 0
    med = np.median(sizes) if len(sizes) else 0
    for p in pages:
        top = [l for l in p["lines"] if l["y0"] < 0.35 and l["nchars"] >= 3]
        if top:
            t = max(top, key=lambda l: l["size"])
            if t["size"] >= 1.15 * med:
                tsz.append(t["size"]); ty.append(t["y0"]); tx.append(t["x0"]); ttxt.append(re.sub(r"\W+", " ", t["text"].lower()).strip())
                continue
        no_title += 1
    F["frac_pages_no_title"] = no_title / n
    F["title_size_cv"] = float(np.std(tsz) / max(np.mean(tsz), 1e-6)) if len(tsz) > 1 else 0.0
    F["title_y_std"] = float(np.std(ty)) if len(ty) > 1 else 0.0
    F["title_x_std"] = float(np.std(tx)) if len(tx) > 1 else 0.0
    F["title_unique_ratio"] = len(set(ttxt)) / max(len(ttxt), 1) if ttxt else 0.0
    F["title_mean_pt"] = float(np.mean(tsz)) if tsz else 0.0

    # text structure
    all_text = "\n".join(p["text"] for p in pages)
    low = all_text.lower()
    toks = WORD_RE.findall(low)
    nt = max(len(toks), 1)
    F["avg_word_len"] = float(np.mean([len(t) for t in toks])) if toks else 0.0
    F["long_word_share"] = float(np.mean([len(t) > 9 for t in toks])) if toks else 0.0
    F["lexical_diversity"] = len(set(toks[:2000])) / max(min(len(toks), 2000), 1)
    F["tech_term_density"] = sum(t in TECH_TERMS for t in toks) / nt
    lines_all = [l["text"] for p in pages for l in p["lines"]]
    F["bullet_line_frac"] = float(np.mean([bool(BULLET_RE.match(l)) for l in lines_all])) if lines_all else 0.0
    F["bullets_per_page"] = sum(bool(BULLET_RE.match(l)) for l in lines_all) / n
    F["avg_line_words"] = float(np.mean([len(l.split()) for l in lines_all])) if lines_all else 0.0
    sents = [s for s in re.split(r"[.!?]\s+|\n", all_text) if len(s.split()) >= 2]
    F["avg_sentence_words"] = float(np.mean([len(s.split()) for s in sents])) if sents else 0.0
    F["frac_long_lines_gt15"] = float(np.mean([len(l.split()) > 15 for l in lines_all])) if lines_all else 0.0
    F["numbers_per_100w"] = 100 * len(NUM_RE.findall(all_text)) / nt
    F["has_url"] = float(bool(URL_RE.search(all_text)))
    F["upper_ratio"] = sum(c.isupper() for c in all_text) / max(sum(c.isalpha() for c in all_text), 1)
    c_lines = Counter(re.sub(r"\W+", " ", l.lower()).strip() for l in lines_all if len(l) > 3)
    F["repeated_line_frac"] = sum(v for v in c_lines.values() if v > 1) / max(sum(c_lines.values()), 1)
    F["lines_per_page"] = len(lines_all) / n

    # structure: section coverage
    sec_hits = {k: bool(r.search(low)) for k, r in SECTION_RES.items()}
    F["sections_covered"] = float(sum(sec_hits.values()))
    F["sections_frac"] = F["sections_covered"] / len(SECTION_RES)
    first, last = pages[: min(2, n)], pages[-min(2, n):]
    F["intro_in_first2"] = float(any(SECTION_RES["intro"].search(p["text"]) or SECTION_RES["problem"].search(p["text"]) for p in first))
    F["closing_in_last2"] = float(any(CLOSING_RE.search(p["text"]) for p in last))
    F["first_page_words"] = float(pages[0]["words"])
    F["last_page_words"] = float(pages[-1]["words"])
    # order of canonical sections (problem -> solution -> technical -> impact) as a sequence score
    pos = {}
    for k in ("problem", "solution", "technical", "impact", "future"):
        for i, p in enumerate(pages):
            if SECTION_RES[k].search(p["text"]):
                pos[k] = i; break
    seq = [pos[k] for k in ("problem", "solution", "technical", "impact", "future") if k in pos]
    F["section_order_score"] = float(np.mean([a <= b for a, b in zip(seq, seq[1:])])) if len(seq) > 1 else 0.0
    F["frac_pages_with_section_kw"] = float(np.mean([any(r.search(p["text"]) for r in SECTION_RES.values()) for p in pages]))

    # embedded graphics (text-layer pages only)
    imgs = [p["n_img"] for p in pages]; cov = [p["img_cov"] for p in pages]; dr = [p["n_draw"] for p in pages]
    F["img_per_page"] = _stat(imgs, np.mean, NAN)
    F["frac_pages_with_img"] = _stat([float(v > 0) for v in imgs if not math.isnan(v)], np.mean, NAN)
    F["img_cov_mean"] = _stat(cov, np.mean, NAN)
    F["drawings_per_page"] = _stat(dr, np.mean, NAN)
    F["frac_pages_with_drawings"] = _stat([float(v > 15) for v in dr if not math.isnan(v)], np.mean, NAN)

    # pixel-level (all pages, both formats)
    px = [p["px"] for p in pages]
    g = lambda k: np.array([d[k] for d in px], float)
    F["ink_mean"] = g("ink").mean(); F["ink_std"] = g("ink").std()
    F["visual_area_mean"] = g("visual").mean(); F["visual_area_std"] = g("visual").std()
    F["frac_pages_visual_gt5"] = (g("visual") > 0.05).mean()
    F["frac_pages_visual_lt1"] = (g("visual") < 0.01).mean()
    F["visual_cells_mean"] = g("visual_cells").mean()
    F["saturation_mean"] = g("sat_ink").mean()
    F["n_colors_mean"] = g("n_colors").mean(); F["n_colors_std"] = g("n_colors").std()
    F["empty_cells_mean"] = g("empty_cells").mean()
    F["ink_cx_std"] = g("cx").std(); F["ink_cy_mean"] = g("cy").mean()
    F["bg_luma_mean"] = g("bg_luma").mean(); F["bg_luma_std"] = g("bg_luma").std()
    bgs = np.array([d["bg_rgb"] for d in px])
    F["bg_color_std"] = float(bgs.std(axis=0).mean())
    F["bg_frac_mean"] = g("bg_frac").mean()
    H = np.array([d["hist"] for d in px])
    if n > 1:
        dists = [0.5 * np.abs(H[i] - H[j]).sum() for i in range(n) for j in range(i + 1, n)]
        F["palette_dist_mean"] = float(np.mean(dists)); F["palette_dist_max"] = float(np.max(dists))
    else:
        F["palette_dist_mean"] = F["palette_dist_max"] = 0.0

    # relevance (TF-IDF similarity against reference corpora: SIH problem statements + syllabi)
    F.update(relevance_features(all_text, ref))
    return F


def relevance_features(text, ref):
    keys = ["sim_ps_max", "sim_ps_top3", "sim_syl_ai", "sim_syl_app", "sim_syl_pps", "sim_syl_max", "mentions_ps_id"]
    out = OrderedDict((k, 0.0) for k in keys)
    out["mentions_ps_id"] = float(bool(re.search(r"SIH\s?\d{4,6}|PS\s?(?:id|no|number)?\s?[:\-]?\s?\d{3,5}|problem\s+statement", text, re.I)))
    if ref is None or not text.strip():
        return out
    v = ref["vectorizer"].transform([text])
    sims = (ref["matrix"] @ v.T).toarray().ravel()   # rows are L2-normalised tf-idf vectors
    lab = np.array(ref["labels"])
    ps = np.sort(sims[lab == "ps"])[::-1]
    out["sim_ps_max"] = float(ps[0]); out["sim_ps_top3"] = float(ps[:3].mean())
    for s in ("ai", "app", "pps"):
        m = sims[lab == s]
        out[f"sim_syl_{s}"] = float(m.max()) if m.size else 0.0
    out["sim_syl_max"] = max(out["sim_syl_ai"], out["sim_syl_app"], out["sim_syl_pps"])
    return out


# ----------------------------------------------------------------------------- public API
_REF = None


def load_reference(path=None):
    global _REF
    import pickle
    path = Path(path or C.MODELS_DIR / "reference.pkl")
    if _REF is None or _REF.get("_path") != str(path):
        with open(path, "rb") as f:
            _REF = pickle.load(f)
        _REF["_path"] = str(path)
    return _REF


def extract_features(path, cache_dir=None, ref=None):
    """Extract the full feature vector for a PPT/PPTX/PDF file."""
    path = Path(path)
    ref = ref if ref is not None else load_reference()
    cache_dir = Path(cache_dir or C.CACHE_DIR / "pdf")
    pdf = to_pdf(path, cache_dir)
    doc = fitz.open(pdf)
    n_total = len(doc)
    if n_total == 0:
        raise ValueError(f"{path.name} has no pages")
    pages = [_analyse_page(doc[i]) for i in range(min(n_total, C.MAX_PAGES))]
    doc.close()
    F = aggregate(pages, n_total, ref)
    return OrderedDict((k, float(v)) for k, v in F.items())
