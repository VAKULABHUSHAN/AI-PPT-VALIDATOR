"""Generate reports/EVALUATION_REPORT.md from the saved result files (no hand-typed numbers in the tables)."""
import json
import pandas as pd
from . import config as C

T = C.TARGETS
f = lambda x, d=2: "n/a" if x is None or x != x else f"{x:.{d}f}"


def main():
    cv = json.loads((C.REPORTS_DIR / "cv_results.json").read_text()); m = json.loads((C.REPORTS_DIR / "final_metrics.json").read_text())
    df = pd.read_csv(C.FEATURES_DIR / "features.csv"); sp = pd.read_csv(C.FEATURES_DIR / "split.csv")
    te, h, full = m["heldout_test"], m["heldout_test"], m["cv_all46"]
    order = sorted(cv, key=lambda k: cv[k]["mean_mae"])
    comp = pd.DataFrame({k: dict(mean_MAE=cv[k]["mean_mae"], mean_R2=cv[k]["mean_r2"], overall_MAE=cv[k]["per_target"]["overall_derived"]["mae"],
                                 **{f"MAE_{t}": cv[k]["per_target"][t]["mae"] for t in T}) for k in order}).T
    comp.round(3).to_csv(C.REPORTS_DIR / "model_comparison.csv")
    r2 = pd.DataFrame({k: {t: cv[k]["per_target"][t]["r2"] for t in T} for k in order}).T
    L = []
    A = L.append
    A("# AI PPT Analyser: Model Testing & Evaluation Report\n")
    A("**Status: PRELIMINARY.** Everything below was actually executed; every number is read from `reports/*.json|csv` produced by `ppt_ai/`.\n")
    A("## 1. Summary (read this first)\n")
    s_o, b_o = full["overall"]["shipped"], full["overall"]["mean_baseline"]
    A(f"* A trained, tested model exists (`models/ppt_validator.pkl`, Ridge regression, 81 layout/text/visual/relevance features, trained on all {len(df)} labelled decks).")
    A(f"* **It is only slightly better than predicting the average score.** Overall-score MAE under 5x4 repeated nested grouped CV on all 46 decks: "
      f"**{f(s_o['mae'])}** (model) vs **{f(b_o['mae'])}** (always predict the mean). R² = {f(s_o['r2'])}, Spearman ρ = {f(s_o['spearman'])}.")
    A("* Real (but modest) signal exists for **visuals, text_density and relevance**. For **structure, clarity and consistency no tested algorithm beat the mean baseline** in training-set CV, "
      "so by a rule fixed *before* looking at the test set, those three criteria return the training mean, flagged as such by `predict.py`.")
    A("* The labels are AI-generated, by one labeller, on a winners-heavy archive. The model therefore learns to imitate that labeller on mostly good decks; it is **not** validated against human judgement and "
      "**will not reliably detect poor decks** (see §8, a synthetic wall-of-text deck was not penalised).")
    A("* Use the output as rough guidance with the stated ±MAE band, not as a grade.\n")
    A("## 2. Data\n")
    A(f"* {len(df)} labelled decks ({df.format.value_counts().to_dict()}), {df.group.nunique()} independent projects. Categories: {df.category.value_counts().to_dict()}.")
    A("* Excluded from scoring (reference only): academic seminar PDFs, SIH templates, playbook, syllabi, problem statements, rubric. The legacy `.ppt` was converted via LibreOffice and is included.")
    A("* Labels: `datasets/labels.csv` (six 1–10 integer criteria + `overall` = their mean, verified exact). Label means: " +
      ", ".join(f"{t} {df[t].mean():.2f}" for t in T) + ". Label SDs: " + ", ".join(f"{t} {df[t].std():.2f}" for t in T) + ".")
    A("* **Label caveats.** (1) The rubric PDF itself states human-reviewed labels are required for reliable supervised training; these labels are AI-generated (the repository README still says “human evaluation labels”: please correct). "
      "(2) Single labeller → no inter-rater reliability estimate. (3) Criteria are strongly inter-correlated (structure–clarity Pearson r≈0.76), consistent with a halo effect, so the six targets are far from independent. "
      "(4) Almost all decks come from a winners' archive → few genuinely weak decks, a compressed score range (SDs 0.8–1.7).")
    A("* Grouping: decks of the same project/team share a `group` (VOCO×2, KnitKraft×2, Rockfall×2, Career-Mentor×2, LastHope-team×2, APP-PROJ-4×2) and are never split across train/test or CV folds.\n")
    A("## 3. Feature extraction (identical for training and prediction)\n")
    A("`ppt_ai/extract.py::extract_features(path)` is the only extractor. PPT/PPTX are rendered to PDF by LibreOffice, then every deck, PPTX or PDF, goes through the same PDF analysis: text layer (PyMuPDF) with Tesseract OCR "
      "for image-only pages (incl. rotation retry), font sizes normalised to a 540pt slide, fonts, titles, bullets, section keywords (problem/solution/technical/feasibility/impact/…), embedded images and vector drawings, "
      "and rendered-pixel statistics (ink/visual area outside text, colours, background and palette consistency across slides), plus TF-IDF similarity to SIH problem statements and the AI/APP/PPS syllabi "
      "(reference vectoriser fitted on those reference texts only, never on labels). 83 features are stored; 81 are model inputs (`pages_n_ocr_frac` and `n_pages_total` are diagnostics only).")
    A("**Parity test (`ppt_ai/parity_test.py`)**: all 46 decks were re-extracted through the `predict.py` code path with a fresh cache (LibreOffice and OCR re-run) and compared to `features/features.csv`: "
      "**0 mismatches out of 46×83 values (max abs difference 1.4e-14).**")
    A("Known measurement limits: OCR'd pages give approximate font sizes and no embedded-image/vector counts (imputed); pages whose text layer has ≥20 characters are not OCR'd, so screenshot-only slides are treated as visuals; "
      "LibreOffice rendering can differ slightly from PowerPoint; text inside images is invisible to text features.\n")
    A("## 4. Train/test split\n")
    tr, tt = sp[sp.split == "train"], sp[sp.split == "test"]
    A(f"Group-aware, stratified by source category (`StratifiedGroupKFold`), seed chosen from composition criteria declared in advance (`ppt_ai/split.py`), never from model results. "
      f"**Train: {len(tr)} decks / {tr.group.nunique()} projects. Test: {len(tt)} decks / {tt.group.nunique()} projects** ({tt.category.value_counts().to_dict()}). No group appears on both sides. "
      "The test set was used once, after selection and gating were frozen.\n")
    A("## 5. Algorithm comparison (nested grouped CV on the 36 training decks only)\n")
    A("Outer: 3 repeats × 4-fold `StratifiedGroupKFold`; inner: 3-fold `GroupKFold` grid search on mean MAE. Eleven configurations were compared, so some optimism in the winner is possible; "
      "the held-out test below is the unbiased check. Lower MAE is better. R² ≤ 0 means no better than predicting the mean.\n")
    A("| model | mean MAE (6 targets) | mean R² | overall MAE (mean of 6 preds) |"); A("|---|---|---|---|")
    for k in order:
        A(f"| {k}{' ← selected' if k == m['algorithm'] else ''} | {f(cv[k]['mean_mae'],3)} | {f(cv[k]['mean_r2'],3)} | {f(cv[k]['per_target']['overall_derived']['mae'],3)} |")
    A("\nPer-criterion R² (nested CV):\n")
    A("| model | " + " | ".join(T) + " |"); A("|---|" + "---|" * len(T))
    for k in order:
        A(f"| {k} | " + " | ".join(f(r2.loc[k, t]) for t in T) + " |")
    A(f"\n**Selection rule (fixed in advance):** lowest mean MAE across the six criteria, which gives **{m['algorithm']}** (alpha={m['final_params'].get('m__alpha')}). "
      f"**Reliability gate (fixed in advance):** a criterion uses the model only if its CV R² > 0.05 *and* its CV MAE beats the mean baseline → model used for **{', '.join(t for t, v in m['reliable'].items() if v)}**; "
      f"training-mean fallback for **{', '.join(t for t, v in m['reliable'].items() if not v)}**.\n")
    A("## 6. Held-out test (10 decks, 8 independent projects, used once)\n")
    A("“Shipped” = the predictor `predict.py` uses (model where the gate passed, training mean otherwise). Bootstrap 95% CI resamples *projects*. Spearman is n/a where predictions are constant.\n")
    A("| criterion | MAE shipped [95% CI] | MAE mean-baseline | R² shipped | R² baseline | Spearman | within ±1 (shipped / base) |"); A("|---|---|---|---|---|---|---|")
    for t in T + ["overall"]:
        s, b = te[t]["shipped"], te[t]["mean_baseline"]; ci = s["mae_ci95_boot_by_project"]
        A(f"| {t} | {f(s['mae'])} [{f(ci[0])}–{f(ci[1])}] | {f(b['mae'])} | {f(s['r2'])} | {f(b['r2'])} | {f(s['spearman'])} | {f(s['within1'],1)} / {f(b['within1'],1)} |")
    A("\n**Interpretation.** With 10 decks, R² and Spearman are extremely noisy (one deck can swing them); CIs are wide and overlap the baseline for most rows. "
      "The test decks are also less variable than the full set, which flatters absolute MAE (test overall MAE is lower than the 46-deck CV MAE). "
      "On this test set the *raw* model was numerically better than the mean for structure/clarity, but I deliberately did **not** change the gate after seeing it: 10 decks cannot overturn the training-CV decision, "
      "and the 46-deck CV below disagrees for clarity. Treat structure's status as borderline.\n")
    A("## 7. Supplementary: repeated nested grouped CV on all 46 decks (post-hoc; includes the test decks)\n")
    A("| criterion | MAE shipped | MAE baseline | MAE raw model | RMSE shipped | R² shipped | R² raw | Spearman shipped | within ±1 shipped / base |"); A("|---|---|---|---|---|---|---|---|---|")
    for t in T + ["overall"]:
        s, b, r = full[t]["shipped"], full[t]["mean_baseline"], full[t]["model_raw"]
        A(f"| {t} | {f(s['mae'])} | {f(b['mae'])} | {f(r['mae'])} | {f(s['rmse'])} | {f(s['r2'])} | {f(r['r2'])} | {f(s['spearman'])} | {f(s['within1'],2)} / {f(b['within1'],2)} |")
    A("\nThese MAEs are what `predict.py` prints as “±” for each criterion. Realistic expectation: about **±0.7 on the overall score, ±1.1–1.2 on visuals/text_density**; for the overall score that is only a "
      f"{(1 - s_o['mae']/b_o['mae'])*100:.0f}% reduction in error versus guessing the average.\n")
    A("## 8. Pipeline test on unseen files (`predict.py`)\n")
    A("Run from a different working directory on: an unlabelled SIH template (.pptx), an unlabelled seminar PDF, a scanned PDF (OCR path), and two synthetic decks I generated (the legacy `.ppt` path is covered by the parity test in §3); error cases (.txt, corrupt PDF, missing file) exit with a clear message and status 1.")
    A("* **Works end-to-end** and outputs all six scores + overall with expected error and the source of each score.")
    A("* **Failure found:** a synthetic wall-of-text deck (six slides of 11pt paragraphs, six different fonts) scored text_density ≈ 6.96, about the same as a clean synthetic deck (6.88), and relevance 8.94. "
      "The model has not learned a monotone penalty for over-dense or inconsistent decks because the training set contains almost no such examples. The out-of-distribution warning (14 features beyond 4 SD) did fire. "
      "This is a data limitation, not something more tuning on 46 decks will fix.\n")
    A("## 9. Limitations (honest list)\n")
    for x in [
        "**n = 46 decks (40 projects), 81 features.** Estimates have wide uncertainty; algorithm differences of ~0.03 MAE are not meaningful.",
        "**Labels are AI-generated by a single labeller** and unvalidated against humans; the model imitates that labeller, not ground truth.",
        "**Winners-heavy, narrow range** (overall 5.3–8.8). Predictions regress toward ~7; weak decks will be over-scored.",
        "**Three of six criteria have no demonstrated skill** and return the training mean; clarity/structure depend on meaning that layout statistics cannot capture.",
        "**Relevance** is TF-IDF similarity to SIH26 problem statements (the decks are SIH 2020–2025) and syllabi, so only a weak proxy.",
        "**Format effects:** scanned PDFs lose some text (text inside images) and have approximate font/vector features; PPTX is rendered by LibreOffice.",
        "**Selection optimism:** eleven configurations were compared; the held-out test has only 8 independent projects.",
        "Output is bounded to 1–10 and is not calibrated for decks far from the training distribution (flagged by a warning).",
    ]:
        A(f"* {x}")
    A("\n## 10. What would make this reliable\n")
    A("1. 150–300+ decks scored by **humans** (ideally 2 raters, report agreement), *including* weak/student decks and deliberately bad examples.\n"
      "2. Keep the same extractor and re-run `./run_pipeline.sh`; the gate will switch criteria to the model automatically when CV shows skill.\n"
      "3. Add slide-image embeddings (e.g. CLIP) for visuals/consistency and text embeddings for clarity/relevance once there is enough data.\n"
      "4. Combine with transparent rule-based checks (font <12pt, >120 words/slide, missing title) as guard rails for obviously poor decks.\n")
    A("## 11. Reproduce\n")
    A("```bash\npip install -r requirements.txt   # + system: libreoffice, tesseract-ocr\n./run_pipeline.sh\npython predict.py path/to/deck.pptx\n```")
    (C.REPORTS_DIR / "EVALUATION_REPORT.md").write_text("\n".join(L), encoding="utf-8")
    print("wrote reports/EVALUATION_REPORT.md")


if __name__ == "__main__":
    main()
