class RecommendationAgent:
    def recommend(self, prediction_label, analysis):
        tips = []
        if prediction_label in ("Poor", "Very Poor", "Severe") or analysis["alerts"]:
            tips += [
                "Consider reducing strenuous outdoor activity, especially if you are sensitive to pollution.",
                "If available, check a trusted local air-quality advisory before planning outdoor activities.",
                "Keep windows closed during high-pollution periods when outdoor air is worse than indoor air."
            ]
        elif prediction_label == "Moderate":
            tips += [
                "Sensitive people should monitor symptoms and local air-quality updates.",
                "Consider limiting prolonged heavy exertion outdoors if you notice irritation."
            ]
        else:
            tips += ["Continue checking local air-quality updates; conditions can change during the day."]
        tips.append("These are general educational suggestions, not medical advice.")
        return tips
