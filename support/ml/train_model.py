import pandas as pd
import joblib

from pathlib import Path
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

train_data = pd.read_csv("datasets/train_tickets.csv")
test_data = pd.read_csv("datasets/test_tickets.csv")

X_train = train_data["text"]
y_train = train_data["category_truth"]

X_test = test_data["text"]
y_test = test_data["category_truth"]

model = Pipeline([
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

print("Training Character TF-IDF + Linear SVM...")

model.fit(X_train, y_train)

y_pred = model.predict(X_test)

print("\nFINAL MODEL EVALUATION")
print("------------------------------")
print(f"Accuracy: {accuracy_score(y_test, y_pred) * 100:.2f}%")

print("\nClassification Report:")
print(classification_report(y_test, y_pred, zero_division=0))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

Path("artifacts").mkdir(exist_ok=True)

joblib.dump(model, "artifacts/ticket_classifier.joblib")

print("\nFinal model saved successfully!")