"""Build models/reference.pkl : TF-IDF over SIH problem statements + syllabus chunks.
Fit on reference text only (no labels), so it cannot leak label information."""
import io, pickle, re, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
import pymupdf as fitz
from sklearn.feature_extraction.text import TfidfVectorizer
from . import config as C


def pdf_text_pages(path, ocr_if_empty=True):
    import pytesseract
    from PIL import Image
    out = []
    for p in fitz.open(path):
        t = p.get_text()
        if len(t.strip()) < 300 and ocr_if_empty:
            pix = p.get_pixmap(dpi=200)
            t = t + " " + pytesseract.image_to_string(Image.open(io.BytesIO(pix.tobytes("png"))), lang="eng")
        out.append(t)
    return out


def main():
    docs, labels = [], []
    ps = pd.read_csv(C.DATASETS / "problem statements" / "ps-sih-csv.csv", encoding="utf-8-sig")
    for _, r in ps.iterrows():
        docs.append(f"{r.get('title','')} {r.get('theme','')} {r.get('category','')} {r.get('description','')}")
        labels.append("ps")
    for key, f in [("ai", "ai-sub.pdf"), ("app", "app-sub.pdf"), ("pps", "pps-sub.pdf")]:
        pages = pdf_text_pages(C.DATASETS / "syllabus" / f)
        step = 4 if len(pages) > 10 else 1          # chunk big curricula into ~4-page course blocks
        for i in range(0, len(pages), step):
            chunk = " ".join(pages[i:i + step])
            if len(chunk.split()) >= 20:
                docs.append(chunk); labels.append(key)
        print(key, len(pages), "pages ->", labels.count(key), "chunks")
    docs = [re.sub(r"\s+", " ", d) for d in docs]
    vec = TfidfVectorizer(stop_words="english", sublinear_tf=True, min_df=2, max_df=0.6, ngram_range=(1, 1),
                          token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z\-]{2,}\b")
    M = vec.fit_transform(docs)
    C.MODELS_DIR.mkdir(exist_ok=True)
    with open(C.MODELS_DIR / "reference.pkl", "wb") as f:
        pickle.dump(dict(vectorizer=vec, matrix=M.tocsr(), labels=labels, n_docs=len(docs)), f, protocol=4)
    print("reference docs:", {k: labels.count(k) for k in set(labels)}, "vocab", len(vec.vocabulary_))


if __name__ == "__main__":
    main()
