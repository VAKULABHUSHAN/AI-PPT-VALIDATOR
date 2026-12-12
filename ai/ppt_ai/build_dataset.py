"""Build features/features.csv by joining labels.csv with extracted features (resumable)."""
import argparse, json, re, sys, time, warnings
from pathlib import Path
import pandas as pd
warnings.filterwarnings("ignore")
from . import config as C
from .extract import extract_features, load_reference

SKIP_DIRS = {"academic_seminars", "templates", "syllabus", "problem statements"}


def project_group(fn: str) -> str:
    """Decks of the same project/team share a group so they never straddle train/test."""
    s = fn.lower()
    m = re.match(r"sih(\d{4})_([a-z0-9]+)_", s)
    if m:
        return re.sub(r"^sih", "", m.group(2))          # e.g. rk774 (both VOCO decks), 25071 (both rockfall), 1309 (KnitKraft)
    if "career-mentor" in s or "career mentor" in s:
        return "career-mentor"
    if "lasthope" in s:
        return "lasthope-team"
    if re.match(r"app[ -]proj[ -]4", s):
        return "app-proj-4"
    return re.sub(r"\.\w+$", "", s)


def find_files():
    idx = {}
    for p in C.DATASETS.rglob("*"):
        if p.is_file() and p.suffix.lower() in (".pdf", ".pptx", ".ppt") and not (set(p.relative_to(C.DATASETS).parts) & SKIP_DIRS):
            if p.name == "evaluation_rubrics.pdf":
                continue
            idx.setdefault(p.name, []).append(p)
    return idx


def category_of(path: Path) -> str:
    rel = path.relative_to(C.DATASETS).parts
    return "SIH" if rel[0] == "SIH" else ("student" if rel[0] == "student_projects" else "hackathon")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--budget", type=float, default=1e9, help="seconds"); a = ap.parse_args()
    t0 = time.time()
    labels = pd.read_csv(C.DATASETS / "labels.csv", encoding="utf-8-sig")
    idx = find_files(); ref = load_reference()
    cdir = C.FEATURES_DIR / "per_file"; cdir.mkdir(parents=True, exist_ok=True)
    rows, missing = [], []
    for _, r in labels.iterrows():
        fn = r["filename"]
        cands = idx.get(fn, [])
        if len(cands) != 1:
            missing.append((fn, len(cands))); continue
        f = cands[0]; cache = cdir / (re.sub(r"[^\w.\-]", "_", fn) + ".json")
        if cache.exists():
            feats = json.loads(cache.read_text())
        else:
            if time.time() - t0 > a.budget:
                continue
            s = time.time()
            try:
                feats = extract_features(f, ref=ref)
            except Exception as e:
                print("FAILED", fn, repr(e)); missing.append((fn, "failed")); continue
            cache.write_text(json.dumps(feats)); print(f"extracted {fn[:60]:60s} {time.time()-s:5.1f}s", flush=True)
        row = dict(filename=fn, group=project_group(fn), category=category_of(f), format=f.suffix.lower().lstrip("."),
                   year=(re.match(r"SIH(\d{4})", fn).group(1) if fn.startswith("SIH2") else ""))
        row.update({k: r[k] for k in C.TARGETS + [C.OVERALL]})
        row.update(feats); rows.append(row)
    done = len(rows)
    print(f"{done}/{len(labels)} decks have features; problems: {missing}")
    if done == len(labels):
        df = pd.DataFrame(rows); df.to_csv(C.FEATURES_DIR / "features.csv", index=False)
        print("wrote features/features.csv", df.shape)
    else:
        print("INCOMPLETE - re-run to continue")


if __name__ == "__main__":
    main()
