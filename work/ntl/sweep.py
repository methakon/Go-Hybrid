#!/usr/bin/env python3
"""Time-boxed config sweep for name-that-llm stylometry.

Chance = 1/18 = 0.056. Anything under ~0.20 is not worth submitting.
Reports CV accuracy per config so the choice is evidence, not vibes.
"""
import itertools
import sys

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.naive_bayes import ComplementNB, MultinomialNB
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC

DATA = "data"


def load():
    tr = pd.read_csv(f"{DATA}/train.csv")
    X = tr["text"].astype(str).to_numpy(dtype=object)
    y = tr["model"].astype(str).to_numpy(dtype=object)
    return X, y


def configs():
    # (name, vectorizer, classifier)
    V = {
        "char25": lambda: TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5),
                                          sublinear_tf=True, min_df=2, lowercase=False),
        "char26": lambda: TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 6),
                                          sublinear_tf=True, min_df=2, lowercase=False),
        "word12": lambda: TfidfVectorizer(analyzer="word", ngram_range=(1, 2),
                                          sublinear_tf=True, min_df=1, lowercase=True),
        "both": lambda: FeatureUnion([
            ("w", TfidfVectorizer(analyzer="word", ngram_range=(1, 2),
                                  sublinear_tf=True, min_df=1, lowercase=True)),
            ("c", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5),
                                  sublinear_tf=True, min_df=2, lowercase=False)),
        ]),
    }
    C = {
        "svc0.3": lambda: LinearSVC(C=0.3, class_weight="balanced", max_iter=10000),
        "svc1": lambda: LinearSVC(C=1.0, class_weight="balanced", max_iter=10000),
        "svc3": lambda: LinearSVC(C=3.0, class_weight="balanced", max_iter=10000),
        "cnb": lambda: ComplementNB(alpha=0.3),
        "mnb": lambda: MultinomialNB(alpha=0.05),
        "lr": lambda: LogisticRegression(C=10, max_iter=3000, n_jobs=5),
    }
    return V, C


def main():
    X, y = load()
    V, C = configs()
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    results = []
    for vn, cn in itertools.product(V, C):
        pipe = Pipeline([("f", V[vn]()), ("c", C[cn]())])
        try:
            s = cross_val_score(pipe, X, y, cv=cv, scoring="accuracy", n_jobs=5)
        except Exception as e:  # noqa: BLE001
            print(f"{vn:8} {cn:8} FAILED {type(e).__name__}: {e}", flush=True)
            continue
        results.append((s.mean(), s.std(), vn, cn))
        print(f"{vn:8} {cn:8} {s.mean():.4f} +/- {s.std():.4f}", flush=True)

    results.sort(reverse=True)
    print("\n=== best ===")
    for m, sd, vn, cn in results[:5]:
        print(f"  {m:.4f} +/- {sd:.4f}  {vn} + {cn}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
