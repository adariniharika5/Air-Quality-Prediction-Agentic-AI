from agents.validation_agent import ValidationAgent
from agents.analysis_agent import AnalysisAgent

def test_valid_input():
    values = {"pm25": 10, "pm10": 20, "no2": 5, "so2": 2, "co": 0.5, "ozone": 15, "aod": 0.2}
    assert ValidationAgent().validate(values) == []

def test_alerts_trigger():
    values = {"pm25": 120, "pm10": 180, "no2": 110, "so2": 90, "co": 11}
    assert len(AnalysisAgent().analyze(values)["alerts"]) == 5
