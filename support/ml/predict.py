import joblib
from pathlib import Path

MODEL_PATH = Path(__file__).resolve().parents[2] / "artifacts" / "ticket_classifier.joblib"

model = joblib.load(MODEL_PATH)


def predict_ticket_category(ticket_text):
    if not ticket_text or not ticket_text.strip():
        raise ValueError("Ticket description cannot be empty.")

    prediction = model.predict([ticket_text])[0]

    return prediction