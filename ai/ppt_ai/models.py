"""Candidate regressors. Everything is a plain sklearn Pipeline (no custom classes) so the final pickle
loads anywhere with the same scikit-learn version."""
import numpy as np
from sklearn.cross_decomposition import PLSRegression
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import ExtraTreesRegressor, GradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import ElasticNet, Ridge
from sklearn.multioutput import MultiOutputRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from sklearn.svm import SVR

SEED = 42


def _pre(scale):
    steps = [("impute", SimpleImputer(strategy="median", keep_empty_features=True))]
    if scale:
        steps += [("scale", StandardScaler()),
                  ("clip", FunctionTransformer(np.clip, kw_args={"a_min": -4.0, "a_max": 4.0}))]
    return steps


def candidates():
    """name -> (Pipeline, param_grid). Grids are deliberately small (n is tiny)."""
    return {
        "mean_baseline": (Pipeline(_pre(False) + [("m", DummyRegressor(strategy="mean"))]), {}),
        "ridge": (Pipeline(_pre(True) + [("m", Ridge())]), {"m__alpha": [10, 30, 100, 300, 1000]}),
        "elasticnet": (Pipeline(_pre(True) + [("m", ElasticNet(max_iter=20000, random_state=SEED))]),
                       {"m__alpha": [0.03, 0.1, 0.3], "m__l1_ratio": [0.3, 0.7]}),
        "pls": (Pipeline(_pre(True) + [("m", PLSRegression(scale=False))]), {"m__n_components": [1, 2, 3]}),
        "svr_rbf": (Pipeline(_pre(True) + [("m", MultiOutputRegressor(SVR(kernel="rbf", epsilon=0.1, gamma="scale")))]),
                    {"m__estimator__C": [0.3, 1, 3]}),
        "random_forest": (Pipeline(_pre(False) + [("m", RandomForestRegressor(n_estimators=300, random_state=SEED, n_jobs=1))]),
                          {"m__min_samples_leaf": [1, 3], "m__max_features": [0.3, 0.6]}),
        "extra_trees": (Pipeline(_pre(False) + [("m", ExtraTreesRegressor(n_estimators=300, random_state=SEED, n_jobs=1))]),
                        {"m__min_samples_leaf": [1, 3], "m__max_features": [0.3, 0.6]}),
        "grad_boosting": (Pipeline(_pre(False) + [("m", MultiOutputRegressor(GradientBoostingRegressor(
            n_estimators=80, learning_rate=0.05, max_depth=2, subsample=0.8, random_state=SEED)))]),
                          {"m__estimator__n_estimators": [40, 100]}),
    }


# ---------------------------------------------------------------- rubric-driven feature subsets (a-priori, NOT label-selected)
from sklearn.compose import ColumnTransformer  # noqa: E402

_G = dict(
    text=["wpp_mean", "wpp_median", "wpp_std", "wpp_max", "wpp_min", "wpp_cv", "frac_pages_dense_gt100", "frac_pages_dense_gt150",
          "frac_pages_sparse_lt15", "wpp_dev_from_45", "words_total", "lines_per_page", "avg_line_words", "frac_long_lines_gt15",
          "bullet_line_frac", "bullets_per_page"],
    font=["font_p10", "font_median", "font_p90", "font_mean_w", "frac_chars_tiny_lt10", "frac_chars_small_lt14"],
    read=["avg_word_len", "long_word_share", "avg_sentence_words", "lexical_diversity", "tech_term_density", "numbers_per_100w"],
    title=["frac_pages_no_title", "title_unique_ratio", "title_mean_pt"],
    struct=["sections_covered", "sections_frac", "intro_in_first2", "closing_in_last2", "first_page_words", "last_page_words",
            "section_order_score", "frac_pages_with_section_kw", "n_pages", "mentions_ps_id"],
    visual=["img_per_page", "frac_pages_with_img", "img_cov_mean", "drawings_per_page", "frac_pages_with_drawings", "visual_area_mean",
            "frac_pages_visual_gt5", "frac_pages_visual_lt1", "visual_cells_mean", "saturation_mean", "n_colors_mean",
            "empty_cells_mean", "ink_mean", "ink_cy_mean"],
    consist=["font_size_cv", "n_distinct_sizes", "n_font_families", "top_font_share", "title_size_cv", "title_y_std", "title_x_std",
             "bg_luma_std", "bg_color_std", "bg_frac_mean", "palette_dist_mean", "palette_dist_max", "n_colors_std", "ink_std",
             "visual_area_std", "ink_cx_std", "repeated_line_frac"],
    rel=["sim_ps_max", "sim_ps_top3", "sim_syl_ai", "sim_syl_app", "sim_syl_pps", "sim_syl_max", "mentions_ps_id",
         "tech_term_density", "lexical_diversity", "has_url", "long_word_share"],
)
DOMAIN = dict(
    structure=_G["struct"] + _G["title"],
    clarity=_G["read"] + _G["font"] + ["wpp_mean", "avg_line_words", "bullet_line_frac", "frac_long_lines_gt15"],
    visuals=_G["visual"],
    text_density=_G["text"] + _G["font"],
    consistency=_G["consist"],
    relevance=_G["rel"],
)


def domain_pipeline(target, feature_names, model="ridge"):
    idx = [feature_names.index(f) for f in DOMAIN[target] if f in feature_names]
    sel = ("sel", ColumnTransformer([("keep", "passthrough", idx)], remainder="drop"))
    if model == "ridge":
        return Pipeline([sel] + _pre(True) + [("m", Ridge())]), {"m__alpha": [3, 10, 30, 100, 300]}
    if model == "ridge_all":
        return Pipeline(_pre(True) + [("m", Ridge())]), {"m__alpha": [10, 30, 100, 300, 1000]}
    if model == "extra_trees":
        return Pipeline([sel] + _pre(False) + [("m", ExtraTreesRegressor(n_estimators=300, random_state=SEED, n_jobs=1))]), \
               {"m__min_samples_leaf": [1, 3], "m__max_features": [0.5, 1.0]}
    raise ValueError(model)
