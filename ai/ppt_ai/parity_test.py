"""Feature-parity test: features computed by the prediction path (fresh temp cache, predict.predict_file) must equal
the features stored in features/features.csv used for training. Usage: python -m ppt_ai.parity_test [--start N --count M]"""
import argparse, json, sys, time, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from . import config as C
from .build_dataset import find_files


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--start", type=int, default=0); ap.add_argument("--count", type=int, default=999); a = ap.parse_args()
    sys.path.insert(0, str(C.ROOT)); from predict import predict_file
    df = pd.read_csv(C.FEATURES_DIR / "features.csv"); idx = find_files()
    feats = [c for c in df.columns if c not in ("filename", "group", "category", "format", "year") + tuple(C.TARGETS) + (C.OVERALL,)]
    worst, bad = 0.0, []
    for _, row in df.iloc[a.start:a.start + a.count].iterrows():
        res = predict_file(idx[row.filename][0], include_features=True)
        new = res["features"]; d = 0.0
        for f in feats:
            a_, b_ = row[f], new[f]
            if np.isnan(a_) and np.isnan(b_): continue
            if np.isnan(a_) != np.isnan(b_) or abs(a_ - b_) > 1e-6 * max(1, abs(a_)):
                bad.append((row.filename, f, a_, b_))
            else:
                d = max(d, abs(a_ - b_))
        worst = max(worst, d)
        print(f"{row.filename[:62]:62s} {'OK' if not [b for b in bad if b[0]==row.filename] else 'MISMATCH'}", flush=True)
    print(f"checked {len(df.iloc[a.start:a.start+a.count])} decks x {len(feats)} features; mismatches: {len(bad)}; max abs diff {worst:.2e}")
    for b in bad[:10]: print("  ", b)


if __name__ == "__main__":
    main()
