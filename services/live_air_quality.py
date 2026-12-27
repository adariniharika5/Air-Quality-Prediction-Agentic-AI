
import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen


API_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"


def get_live_air_quality(latitude, longitude):
    """Fetch the latest available model-based air-quality conditions."""

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "pm2_5,pm10,nitrogen_dioxide,sulphur_dioxide,"
            "carbon_monoxide,ozone,aerosol_optical_depth,"
            "us_aqi,european_aqi"
        ),
        "timezone": "Asia/Kolkata",
    }

    url = f"{API_URL}?{urlencode(params)}"
    request = Request(
        url,
        headers={"User-Agent": "AirQualityAgent/1.0"},
    )

    try:
        with urlopen(request, timeout=15) as response:
            data = json.loads(response.read().decode("utf-8"))

        current = data.get("current")
        if not current:
            raise ValueError("The API did not return current conditions.")

        required = [
            "pm2_5", "pm10", "nitrogen_dioxide",
            "sulphur_dioxide", "carbon_monoxide",
            "ozone", "aerosol_optical_depth",
        ]

        missing = [
            key for key in required
            if current.get(key) is None
        ]
        if missing:
            raise ValueError(
                "Missing pollutant readings: " + ", ".join(missing)
            )

        return {
            "source": "Open-Meteo Air Quality API (CAMS model data)",
            "time": current.get("time", "Not provided"),
            "latitude": data.get("latitude", latitude),
            "longitude": data.get("longitude", longitude),
            "pm25": float(current["pm2_5"]),
            "pm10": float(current["pm10"]),
            "no2": float(current["nitrogen_dioxide"]),
            "so2": float(current["sulphur_dioxide"]),
            # API CO is in µg/m³; the bundled dataset uses a
            # different-looking scale, so preserve both values.
            "co_ug_m3": float(current["carbon_monoxide"]),
            "co": float(current["carbon_monoxide"]) / 1000.0,
            "ozone": float(current["ozone"]),
            "aod": float(current["aerosol_optical_depth"]),
            "us_aqi": current.get("us_aqi"),
            "european_aqi": current.get("european_aqi"),
        }

    except Exception as exc:
        raise RuntimeError(
            f"Could not fetch air-quality data: {exc}"
        ) from exc
