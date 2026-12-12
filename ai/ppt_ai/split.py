"""Group-aware train/test split. Chosen from composition criteria ONLY (never from model results).

Criteria for an acceptable held-out test set (declared in advance):
  * ~20% of decks (8-12), no project group straddles train/test
  * contains >=1 student deck, >=2 hackathon decks, >=5 SIH decks
  * contains >=1 scanned/OCR-heavy deck and >=1 PPTX
  * overall-label range in test spans >= 2.0 points
The first seed (0,1,2,...) meeting all criteria is used.
"""
import numpy as np, pandas as pd
from sklearn.model_selection import StratifiedGroupKFold
from . import config as C


def make_split(df: pd.DataFrame):
    for seed in range(200):
        sgkf = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=seed)
        tr, te = next(iter(sgkf.split(df, df["category"], df["group"])))
        t = df.iloc[te]
        ok = (8 <= len(t) <= 12 and (t.category == "student").sum() >= 1 and (t.category == "hackathon").sum() >= 2
              and (t.category == "SIH").sum() >= 5 and (t.pages_n_ocr_frac > 0.5).sum() >= 1 and (t.format == "pptx").sum() >= 1
              and t.overall.max() - t.overall.min() >= 2.0
              and not (set(df.iloc[tr].group) & set(t.group)))
        if ok:
            return seed, df.index[tr].to_numpy(), df.index[te].to_numpy()
    raise RuntimeError("no acceptable split found")


if __name__ == "__main__":
    df = pd.read_csv(C.FEATURES_DIR / "features.csv")
    seed, tr, te = make_split(df)
    df["split"] = "train"; df.loc[te, "split"] = "test"
    df[["filename", "group", "category", "format", "split"]].to_csv(C.FEATURES_DIR / "split.csv", index=False)
    t = df.loc[te]
    print("seed", seed, "| train", len(tr), "test", len(te), "| test groups", t.group.nunique())
    print(t[["filename", "category", "format", "overall"]].to_string(index=False))
    print(t.category.value_counts().to_dict(), "| test overall mean %.2f vs train %.2f" % (t.overall.mean(), df.loc[tr].overall.mean()))
