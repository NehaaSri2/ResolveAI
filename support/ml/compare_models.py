import pandas as pd

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.model_selection import StratifiedKFold, cross_validate

data = pd.read_csv("datasets/train_tickets.csv")

X = data["text"]
y = data["category_truth"]

models = {
    "Word TF-IDF + Logistic Regression": Pipeline([
        ("tfidf", TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=10000
        )),
        ("classifier", LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            random_state=42
        ))
    ]),

    "Word TF-IDF + Linear SVM": Pipeline([
        ("tfidf", TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=10000
        )),
        ("classifier", LinearSVC(
            class_weight="balanced",
            random_state=42
        ))
    ]),

    "Character TF-IDF + Linear SVM": Pipeline([
        ("tfidf", TfidfVectorizer(
            analyzer="char_wb",
            ngram_range=(2, 5),
            max_features=20000
        )),
        ("classifier", LinearSVC(
            class_weight="balanced",
            random_state=42
        ))
    ])
}

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

print("\nMODEL COMPARISON - 5-FOLD CROSS VALIDATION")
print("=" * 55)

for name, model in models.items():
    scores = cross_validate(
        model,
        X,
        y,
        cv=cv,
        scoring=["accuracy", "f1_macro"],
        n_jobs=-1
    )

    print(f"\n{name}")
    print(f"Accuracy: {scores['test_accuracy'].mean():.4f}")
    print(f"Macro F1: {scores['test_f1_macro'].mean():.4f}")
    print(f"F1 Std:   {scores['test_f1_macro'].std():.4f}")

print("\nComparison completed!")