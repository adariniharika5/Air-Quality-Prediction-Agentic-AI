import pandas as pd

FEATURES = ["PM2.5", "PM10", "NO2", "SO2", "CO", "O3"]

LABELS = {
    0: "Good",
    1: "Satisfactory",
    2: "Moderate",
    3: "Poor",
    4: "Very Poor",
    5: "Severe",
}

LABEL_TO_ID = {label: class_id for class_id, label in LABELS.items()}


class PredictionAgent:
    def __init__(self, model):
        self.model = model

    def predict(self, values):
        row = pd.DataFrame([{
            "PM2.5": float(values["pm25"]),
            "PM10": float(values["pm10"]),
            "NO2": float(values["no2"]),
            "SO2": float(values["so2"]),
            "CO": float(values["co"]),
            "O3": float(values["ozone"]),
        }], columns=FEATURES)

        predicted_label = str(self.model.predict(row)[0])

        return {
            "class_id": LABEL_TO_ID.get(predicted_label, -1),
            "label": predicted_label,
        }
