"""Nested, group-aware cross-validation on the TRAINING set only.
outer: repeated StratifiedGroupKFold (strata = source category)   -> unbiased estimate
inner: GroupKFold(3) grid-search on mean MAE across the six targets -> hyper-parameter tuning
Usage: python -m ppt_ai.select_model --models ridge,random_forest   (results are appended to reports/cv_results.json)"""
import argparse, json, time, warnings
import numpy as np
from sklearn.base import clone
from sklearn.model_selection import GridSearchCV, GroupKFold, StratifiedGroupKFold
warnings.filterwarnings("ignore")
from . import config as C
from .common import load, metrics
from .models import candidates

N_SPLITS, N_REPEATS = 4, 3


def nested_cv(name, pipe, grid, X, Y, groups, strata):
    oof = np.full((N_REPEATS,) + Y.shape, np.nan)
    chosen = []
    for rep in range(N_REPEATS):
        outer = StratifiedGroupKFold(n_splits=N_SPLITS, shuffle=True, random_state=100 + rep)
        for tr, te in outer.split(X, strata, groups):
            est = clone(pipe)
            if grid:
                est = GridSearchCV(est, grid, cv=GroupKFold(n_splits=3), scoring="neg_mean_absolute_error", n_jobs=1)
                est.fit(X[tr], Y[tr], groups=groups[tr]); chosen.append(est.best_params_)
            else:
                est.fit(X[tr], Y[tr])
            oof[rep, te] = est.predict(X[te]).reshape(len(te), -1)
    per_rep = []
    for rep in range(N_REPEATS):
        per_rep.append([metrics(Y[:, j], oof[rep, :, j]) for j in range(Y.shape[1])])
    return oof, per_rep, chosen


def nested_cv_pertarget(builder, X, Y, groups, strata, feats):
    """Like nested_cv but each target has its own pipeline / feature subset / hyper-parameters."""
    oof = np.full((N_REPEATS,) + Y.shape, np.nan); chosen = []
    for rep in range(N_REPEATS):
        outer = StratifiedGroupKFold(n_splits=N_SPLITS, shuffle=True, random_state=100 + rep)
        for tr, te in outer.split(X, strata, groups):
            for j, t in enumerate(C.TARGETS):
                pipe, grid = builder(t, feats)
                gs = GridSearchCV(pipe, grid, cv=GroupKFold(n_splits=3), scoring="neg_mean_absolute_error", n_jobs=1)
                gs.fit(X[tr], Y[tr, j], groups=groups[tr]); chosen.append({t: gs.best_params_})
                oof[rep, te, j] = gs.predict(X[te])
    per_rep = [[metrics(Y[:, j], oof[r, :, j]) for j in range(Y.shape[1])] for r in range(N_REPEATS)]
    return oof, per_rep, chosen


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--models", default="all"); a = ap.parse_args()
    df, feats = load(); tr = df[df.split == "train"].reset_index(drop=True)
    X, Y = tr[feats].to_numpy(float), tr[C.TARGETS].to_numpy(float)
    groups, strata = tr.group.to_numpy(), tr.category.to_numpy()
    out_path = C.REPORTS_DIR / "cv_results.json"
    res = json.loads(out_path.read_text()) if out_path.exists() else {}
    from .models import domain_pipeline
    cands = candidates()
    pt = {"ridge_pertarget_all": lambda t, f: domain_pipeline(t, f, "ridge_all"),
          "ridge_domain": lambda t, f: domain_pipeline(t, f, "ridge"),
          "extra_trees_domain": lambda t, f: domain_pipeline(t, f, "extra_trees")}
    names = list(cands) if a.models == "all" else a.models.split(",")
    for n in names:
        t0 = time.time()
        if n in pt:
            oof, per_rep, chosen = nested_cv_pertarget(pt[n], X, Y, groups, strata, feats)
        else:
            pipe, grid = cands[n]
            oof, per_rep, chosen = nested_cv(n, pipe, grid, X, Y, groups, strata)
        agg = {}
        for j, t in enumerate(C.TARGETS):
            agg[t] = {k: float(np.nanmean([per_rep[r][j][k] for r in range(N_REPEATS)])) for k in per_rep[0][j]}
            agg[t]["mae_sd_over_repeats"] = float(np.std([per_rep[r][j]["mae"] for r in range(N_REPEATS)]))
        mean_mae = float(np.mean([agg[t]["mae"] for t in C.TARGETS])); mean_r2 = float(np.mean([agg[t]["r2"] for t in C.TARGETS]))
        # overall derived as the mean of the six predicted criteria (rubric definition)
        ov_true = Y.mean(axis=1)
        ov = [metrics(ov_true, oof[r].mean(axis=1)) for r in range(N_REPEATS)]
        agg["overall_derived"] = {k: float(np.nanmean([o[k] for o in ov])) for k in ov[0]}
        res[n] = dict(per_target=agg, mean_mae=mean_mae, mean_r2=mean_r2, seconds=time.time() - t0,
                      params_chosen=[json.dumps(c, sort_keys=True) for c in chosen])
        print(f"{n:15s} mean MAE {mean_mae:.3f}  mean R2 {mean_r2:+.3f}  overall MAE {agg['overall_derived']['mae']:.3f}  ({time.time()-t0:.0f}s)", flush=True)
        out_path.write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
