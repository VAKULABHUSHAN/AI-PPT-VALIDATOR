#!/usr/bin/env bash
# Reproduce everything from the raw datasets/ folder. Run from the project root.
set -euo pipefail
python -m ppt_ai.build_reference                       # TF-IDF reference (problem statements + syllabi)  -> models/reference.pkl
python -m ppt_ai.build_dataset                         # features for the 46 labelled decks                -> features/features.csv
python -m ppt_ai.split                                 # grouped train/test split                          -> features/split.csv
rm -f reports/cv_results.json
python -m ppt_ai.select_model --models mean_baseline,ridge,elasticnet,pls,svr_rbf,random_forest,extra_trees,grad_boosting,ridge_pertarget_all,ridge_domain,extra_trees_domain
python -m ppt_ai.train                                 # final fit, one-shot test, export                  -> models/ppt_validator.pkl
python -m ppt_ai.parity_test                           # train/predict feature-extraction identity check
python -m ppt_ai.make_report                           # -> reports/EVALUATION_REPORT.md
