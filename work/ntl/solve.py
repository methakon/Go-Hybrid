#!/usr/bin/env python3
"""name-that-llm — stylometric authorship attribution.

18 balanced classes, 2699 train rows, 3-row test set. Strong baseline:
char n-gram TF-IDF (word + char views) -> linear SVM / LR ensemble, tuned by CV.
The test set is tiny and the metric is accuracy, so we optimise for confident
per-class separation and inspect the margin for each test row rather than
trusting a single model.
"""
import json
import sys

import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import FeatureUnion
from sklearn.svm import LinearSVC

DATA = "data"


def load():
    tr = pd.read_csv(f"{DATA}/train.csv")
    te = pd.read_csv(f"{DATA}/test.csv")
    return tr, te


def make_pipeline():
    feats = FeatureUnion([
        ("w12", TfidfVectorizer(analyzer="word", ngram_range=(1, 2),
                                sublinear_tf=True, min_df=2, max_features=120_000,
                                lowercase=False)),
        ("c35", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5),
                                sublinear_tf=True, min_df=2, max_features=200_000,
                                lowercase=False)),
        ("c2", TfidfVectorizer(analyzer="char", ngram_range=(2, 3),
                               sublinear_tf=True, min_df=3, max_features=80_000,
                               lowercase=False)),
    ])
    clf = CalibratedClassifierCV(
        LinearSVC(C=0.5, class_weight="balanced", max_iter=5000), cv=3)
    return feats, clf


def main():
    tr, te = load()
    X, y = tr["text"].astype(str).values, tr["model"].values
    print(f"train={X.shape[0]} classes={len(set(y))} test={len(te)}")

    feats, clf = make_pipeline()
    from sklearn.pipeline import Pipeline
    pipe = Pipeline([("f", feats), ("c", clf)])

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    scores = cross_val_score(pipe, X, y, cv=cv, scoring="accuracy", n_jobs=5)
    print(f"CV accuracy: {scores.mean():.4f} +/- {scores.std():.4f}  {np.round(scores,4)}")

    pipe.fit(X, y)
    classes = pipe.classes_
    proba = pipe.predict_proba(te["text"].astype(str).values)

    preds, report = [], []
    for i, row in te.iterrows():
        order = np.argsort(-proba[i])[:3]
        top = [(str(classes[j]), round(float(proba[i][j]), 4)) for j in order]
        preds.append(top[0][0])
        report.append({"id": row["id"], "pred": top[0][0], "top3": top})
        print(f"\n{row['id']}  ->  {top[0][0]}  (margin {top[0][1]-top[1][1]:.3f})")
        for name, p in top:
            print(f"    {name:24} {p:.4f}")

    sub = pd.DataFrame({"id": te["id"], "model": preds})
    sub.to_parquet(f"{DATA}/submission.parquet", index=False)
    json.dump(report, open("prediction_report.json", "w"), indent=1)
    print("\nwrote data/submission.parquet")
    print(sub.to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
