# AI-Based Air Quality Prediction System using Agentic AI

A runnable student project built with Python, Streamlit, Pandas and Scikit-learn.
It predicts an air-quality category from pollutant readings and coordinates analysis,
alerts, recommendations, location selection and input validation through small agents.

## Important about the dataset
### Dataset

This project uses the **Air Quality Data in India  dataset from Kaggle, stored as `data/city_day.csv`.

The dataset contains historical air-quality records for Indian cities, including PM2.5, PM10, NO2, SO2, CO, O3, and AQI categories. The model uses the available pollutant features to predict an experimental AQI category.

Automatic readings are retrieved from the Open-Meteo Air Quality API. These may be model-based estimates rather than direct measurements from a nearby monitoring station.



## AQI class labels used by this demo
0 = Good, 1 = Moderate, 2 = Poor, 3 = Very Poor, 4 = Severe.
These are project-defined labels for demonstration, not an official AQI conversion standard.

## Project structure
- `app.py` — Streamlit user interface
- `agents/` — prediction, analysis, recommendation, location, validation, coordinator agents
- `services/` — dataset/model helpers and optional live-data placeholder
- `data/` — synthetic demo dataset
- `models/` — trained model created automatically
- `tests/` — basic unit tests
