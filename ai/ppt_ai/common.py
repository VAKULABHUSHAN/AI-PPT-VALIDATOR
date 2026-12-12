import numpy as np, pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from scipy.stats import spearmanr
from . import config as C

META = {"filename", "group", "category", "format", "year", "split", "pages_n_ocr_frac", "n_pages_total", *C.TARGETS, C.OVERALL}


def load():
    df = pd.read_csv(C.FEATURES_DIR / "features.csv")
    sp = pd.read_csv(C.FEATURES_DIR / "split.csv")[["filename", "split"]]
    df = df.merge(sp, on="filename")
    feats = [c for c in df.columns if c not in META]
    return df, feats


def metrics(y, p):
    y, p = np.asarray(y, float), np.asarray(p, float)
    rho = spearmanr(y, p).correlation if np.std(p) > 0 and np.std(y) > 0 else float("nan")
    return dict(mae=mean_absolute_error(y, p), rmse=float(np.sqrt(mean_squared_error(y, p))),
                r2=r2_score(y, p), spearman=rho, within1=float(np.mean(np.abs(y - p) <= 1.0)))
