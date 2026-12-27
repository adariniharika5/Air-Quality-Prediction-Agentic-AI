
from agents.validation_agent import ValidationAgent
from agents.prediction_agent import PredictionAgent
from agents.analysis_agent import AnalysisAgent
from agents.recommendation_agent import RecommendationAgent
from agents.location_agent import LocationAgent
from services.live_air_quality import get_live_air_quality


class CoordinatorAgent:
    """Coordinates specialist agents for manual and automatic predictions."""

    def __init__(self, model):
        self.validator = ValidationAgent()
        self.predictor = PredictionAgent(model)
        self.analyzer = AnalysisAgent()
        self.recommender = RecommendationAgent()
        self.location = LocationAgent()

    def run(self, values):
        """Run the existing manual prediction workflow."""
        errors = self.validator.validate(values)
        if errors:
            raise ValueError("; ".join(errors))

        prediction = self.predictor.predict(values)
        analysis = self.analyzer.analyze(values)
        recommendations = self.recommender.recommend(
            prediction["label"], analysis
        )
        location = self.location.describe(
            values.get("city", "Unknown")
        )

        return {
            "mode": "manual",
            "prediction": prediction,
            "analysis": analysis,
            "recommendations": recommendations,
            "location": location,
        }

    
    def run_automatic(self, city, coordinates=None):
        """Fetch API readings for a selected city or browser location."""

        if coordinates is not None:
            latitude, longitude = coordinates
            location = {
                "city": city,
                "coordinates": (latitude, longitude),
                "message": (
                    f"Using browser location: "
                    f"{latitude:.5f}, {longitude:.5f}"
                ),
            }
        else:
            location = self.location.describe(city)

            if not location["coordinates"]:
                raise ValueError(f"Coordinates unavailable for {city}.")

            latitude, longitude = location["coordinates"]

        live = get_live_air_quality(latitude, longitude)


        values = {
            "city": city,
            "pm25": live["pm25"],
            "pm10": live["pm10"],
            "no2": live["no2"],
            "so2": live["so2"],
            "co": live["co"],
            "ozone": live["ozone"],
            "aod": live["aod"],
        }

        errors = self.validator.validate(values)
        if errors:
            raise ValueError("; ".join(errors))

        # This is a model prediction, not the API's official AQI.
        prediction = self.predictor.predict(values)
        analysis = self.analyzer.analyze(values)
        recommendations = self.recommender.recommend(
            prediction["label"], analysis
        )

        return {
            "mode": "automatic",
            "source": live["source"],
            "timestamp": live["time"],
            "api_aqi": {
                "us": live["us_aqi"],
                "european": live["european_aqi"],
            },
            "pollutants": live,
            "prediction": prediction,
            "analysis": analysis,
            "recommendations": recommendations,
            "location": location,
        }
