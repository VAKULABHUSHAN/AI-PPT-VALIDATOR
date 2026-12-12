"""Final training + one-shot held-out evaluation + export of models/ppt_validator.pkl.

Order of operations (nothing below looks at the test set until step 3):
  1. Read the model-selection results (reports/cv_results.json, training decks only) -> algorithm = lowest mean MAE.
     Reliability gate per criterion (declared in advance): use the model only if CV R2 > 0.05 AND CV MAE < mean-baseline MAE.
  2. Fit the selected pipeline on the 36 training decks (alpha tuned by grouped inner CV).
  3. Evaluate ONCE on the 10 held-out decks (8 independent projects).
  4. Supplementary: repeated nested grouped CV on all 46 decks (post-hoc stability estimate; also gives the +/- bands).
  5. Refit on all 46 decks and save the pickle.
"""
import json, pickle, platform, time, warnings
from datetime import datetime, timezone
import numpy as np, pandas as pd, sklearn
from sklearn.base import clone
from sklearn.model_selection import GridSearchCV, GroupKFold, StratifiedGroupKFold
warnings.filterwarnings("ignore")
from . import config as C
from .common import load, metrics
from .models import candidates

R2_GATE = 0.05


def fit_tuned(X, Y, groups, name):
    pipe, grid = candidates()[name]
    gs = GridSearchCV(clone(pipe), grid, cv=GroupKFold(n_splits=min(5, len(set(groups)))), scoring="neg_mean_absolute_error")
    gs.fit(X, Y, groups=groups)
    return gs.best_estimator_, gs.best_params_


def gated_predict(model, X, mean_train, reliable):
    raw = model.predict(X).reshape(len(X), -1)
    out = np.tile(mean_train, (len(X), 1)).astype(float)
    for j, t in enumerate(C.TARGETS):
        if reliable[t]:
            out[:, j] = raw[:, j]
    return np.clip(raw, 1, 10), np.clip(out, 1, 10)


def boot_ci(y, p, groups, n=2000, seed=0):
    rng = np.random.default_rng(seed); ug = np.unique(groups); res = []
    for _ in range(n):
        s = rng.choice(ug, len(ug)); idx = np.concatenate([np.where(groups == g)[0] for g in s])
        res.append(np.mean(np.abs(y[idx] - p[idx])))
    return [float(np.percentile(res, 2.5)), float(np.percentile(res, 97.5))]


def main():
    df, feats = load(); cv = json.loads((C.REPORTS_DIR / "cv_results.json").read_text())
    # ---- 1. selection (training-only CV) --------------------------------------------------------------------------
    eligible = {k: v for k, v in cv.items() if k != "mean_baseline"}
    algo = min(eligible, key=lambda k: eligible[k]["mean_mae"])
    assert algo in candidates(), algo
    base = cv["mean_baseline"]["per_target"]; sel = cv[algo]["per_target"]
    reliable = {t: bool(sel[t]["r2"] > R2_GATE and sel[t]["mae"] < base[t]["mae"]) for t in C.TARGETS}
    print("selected algorithm:", algo, "| reliable criteria:", [t for t, v in reliable.items() if v])

    tr, te = df[df.split == "train"].reset_index(drop=True), df[df.split == "test"].reset_index(drop=True)
    Xtr, Ytr = tr[feats].to_numpy(float), tr[C.TARGETS].to_numpy(float)
    Xte, Yte = te[feats].to_numpy(float), te[C.TARGETS].to_numpy(float)
    # ---- 2/3. fit on train, evaluate once on test -----------------------------------------------------------------
    model, params = fit_tuned(Xtr, Ytr, tr.group.to_numpy(), algo)
    mean_tr = Ytr.mean(axis=0)
    raw, gated = gated_predict(model, Xte, mean_tr, reliable)
    base_pred = np.tile(mean_tr, (len(te), 1))
    rows, test = [], {}
    for j, t in enumerate(C.TARGETS + ["overall"]):
        if t == "overall":
            y = Yte.mean(axis=1); preds = dict(model_raw=raw.mean(axis=1), shipped=gated.mean(axis=1), mean_baseline=base_pred.mean(axis=1))
        else:
            y = Yte[:, j]; preds = dict(model_raw=raw[:, j], shipped=gated[:, j], mean_baseline=base_pred[:, j])
        test[t] = {k: metrics(y, p) for k, p in preds.items()}
        test[t]["shipped"]["mae_ci95_boot_by_project"] = boot_ci(y, preds["shipped"], te.group.to_numpy())
        test[t]["n_decks"] = int(len(y)); test[t]["n_projects"] = int(te.group.nunique())
    te_out = te[["filename", "group", "category"]].copy()
    for j, t in enumerate(C.TARGETS):
        te_out[f"{t}_true"] = Yte[:, j]; te_out[f"{t}_pred"] = gated[:, j].round(2)
    te_out["overall_true"] = Yte.mean(axis=1).round(2); te_out["overall_pred"] = gated.mean(axis=1).round(2)
    te_out.to_csv(C.REPORTS_DIR / "test_predictions.csv", index=False)

    # ---- 4. supplementary nested grouped CV on all 46 (post-hoc) ---------------------------------------------------
    X, Y, g, strata = df[feats].to_numpy(float), df[C.TARGETS].to_numpy(float), df.group.to_numpy(), df.category.to_numpy()
    reps, K = 5, 4
    oof_m, oof_g, oof_b = (np.full((reps,) + Y.shape, np.nan) for _ in range(3))
    for r in range(reps):
        for a, b in StratifiedGroupKFold(n_splits=K, shuffle=True, random_state=500 + r).split(X, strata, g):
            m, _ = fit_tuned(X[a], Y[a], g[a], algo)
            oof_m[r, b], oof_g[r, b] = gated_predict(m, X[b], Y[a].mean(axis=0), reliable)
            oof_b[r, b] = Y[a].mean(axis=0)
    full = {}
    for j, t in enumerate(C.TARGETS):
        full[t] = {k: {m: float(np.mean([metrics(Y[:, j], o[r, :, j])[m] for r in range(reps)])) for m in ("mae", "rmse", "r2", "spearman", "within1")}
                   for k, o in (("model_raw", oof_m), ("shipped", oof_g), ("mean_baseline", oof_b))}
    yo = Y.mean(axis=1)
    full["overall"] = {k: {m: float(np.mean([metrics(yo, o[r].mean(axis=1))[m] for r in range(reps)])) for m in ("mae", "rmse", "r2", "spearman", "within1")}
                       for k, o in (("model_raw", oof_m), ("shipped", oof_g), ("mean_baseline", oof_b))}

    # ---- 5. final refit on all 46 decks ----------------------------------------------------------------------------
    final, fparams = fit_tuned(X, Y, g, algo)
    coef = final.named_steps["m"].coef_; coef = coef.reshape(len(C.TARGETS), -1)
    top = {t: [(feats[i], float(coef[j, i])) for i in np.argsort(-np.abs(coef[j]))[:6]] for j, t in enumerate(C.TARGETS)}
    bundle = dict(
        status="PRELIMINARY - trained on 46 AI-labelled decks; see reports/EVALUATION_REPORT.md",
        algorithm=algo, params=fparams, model=final, targets=C.TARGETS, feature_names=feats,
        reliable=reliable, fallback_mean={t: float(Y[:, j].mean()) for j, t in enumerate(C.TARGETS)},
        expected_mae={t: full[t]["shipped"]["mae"] for t in C.TARGETS + ["overall"]},
        label_range={t: [float(Y[:, j].min()), float(Y[:, j].max())] for j, t in enumerate(C.TARGETS)},
        feature_ref_mean=dict(zip(feats, np.nanmean(X, axis=0).tolist())), feature_ref_std=dict(zip(feats, np.nanstd(X, axis=0).tolist())),
        heldout_test=test, cv_all46=full, n_train=int(len(df)), feature_version=C.FEATURE_VERSION, max_pages=C.MAX_PAGES,
        sklearn_version=sklearn.__version__, python_version=platform.python_version(),
        trained_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )
    C.MODELS_DIR.mkdir(exist_ok=True)
    with open(C.MODELS_DIR / "ppt_validator.pkl", "wb") as f:
        pickle.dump(bundle, f, protocol=4)
    json.dump(dict(algorithm=algo, train_params=params, final_params=fparams, reliable=reliable, heldout_test=test, cv_all46=full, top_coefficients=top,
                   test_decks=te.filename.tolist()), open(C.REPORTS_DIR / "final_metrics.json", "w"), indent=1)
    print("saved models/ppt_validator.pkl")
    print("\nHELD-OUT TEST (10 decks / 8 projects) -- shipped predictor vs mean baseline")
    for t in C.TARGETS + ["overall"]:
        s, b, r_ = test[t]["shipped"], test[t]["mean_baseline"], test[t]["model_raw"]
        print(f"{t:13s} MAE shipped {s['mae']:.2f} [CI {s['mae_ci95_boot_by_project'][0]:.2f}-{s['mae_ci95_boot_by_project'][1]:.2f}]  baseline {b['mae']:.2f}  raw-model {r_['mae']:.2f} | R2 shipped {s['r2']:+.2f} raw {r_['r2']:+.2f} | rho {s['spearman']:+.2f}")
    print("\nALL-46 nested grouped CV (5x4)")
    for t in C.TARGETS + ["overall"]:
        s, b, r_ = full[t]["shipped"], full[t]["mean_baseline"], full[t]["model_raw"]
        print(f"{t:13s} MAE shipped {s['mae']:.2f} baseline {b['mae']:.2f} raw {r_['mae']:.2f} | R2 shipped {s['r2']:+.2f} raw {r_['r2']:+.2f} | rho {s['spearman']:+.2f}")


if __name__ == "__main__":
    main()
