
import streamlit as st
import pandas as pd
from streamlit_geolocation import streamlit_geolocation

from agents.coordinator_agent import CoordinatorAgent
from agents.location_agent import CITY_COORDINATES
from services.data_service import load_dataset, train_or_load_model


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------
st.set_page_config(
    page_title="Air Quality Prediction Agent",
    page_icon="🌍",
    layout="wide",
)

st.title("🌍 AI-Based Air Quality Prediction Agent")
st.caption(
    "Manual ML prediction | Automatic API readings | "
    "Pollutant analysis | Health recommendations"
)


# --------------------------------------------------
# LOAD DATASET AND MODEL
# --------------------------------------------------
@st.cache_resource
def get_coordinator():
    model = train_or_load_model()
    return CoordinatorAgent(model)


@st.cache_data
def get_data():
    return load_dataset()


try:
    df = get_data()
    coordinator = get_coordinator()
except Exception as exc:
    st.error(f"Could not load project data or model: {exc}")
    st.stop()


st.info(
   
    "This project is a demonstration of an AI-based air-quality "
    "prediction and analysis workflow. It is not a substitute for "
    "official air-quality monitoring or health advice."
)


# --------------------------------------------------
# TABS
# --------------------------------------------------
manual_tab, automatic_tab, dataset_tab, about_tab = st.tabs(
    [
        "Manual prediction",
        "Automatic air quality",
        "Explore dataset",
        "About project",
    ]
)


# ==================================================
# MODE 1: MANUAL PREDICTION
# ==================================================
with manual_tab:
    st.subheader("Enter pollutant readings")

    left, right = st.columns(2)

    with left:
        city = st.selectbox(
            "Select location",
            list(CITY_COORDINATES.keys()),
            key="manual_city",
        )

        st.markdown("### Pollutant values")

        pm25 = st.slider("PM2.5 (µg/m³)", 0.0, 500.0, 50.0, 0.5)
        pm10 = st.slider("PM10 (µg/m³)", 0.0, 600.0, 80.0, 0.5)
        no2 = st.slider("NO₂ (µg/m³)", 0.0, 400.0, 30.0, 0.5)
        so2 = st.slider("SO₂ (µg/m³)", 0.0, 300.0, 10.0, 0.5)
        co = st.slider("CO (mg/m³)", 0.0, 50.0, 1.0, 0.1)
        ozone = st.slider("Ozone (O₃, µg/m³)", 0.0, 300.0, 50.0, 0.5)

        manual_run = st.button(
            "Predict manually",
            type="primary",
            use_container_width=True,
            key="manual_predict_button",
        )

    with right:
        st.subheader("Prediction result")

        if manual_run:
            values = {
                "city": city,
                "pm25": pm25,
                "pm10": pm10,
                "no2": no2,
                "so2": so2,
                "co": co,
                "ozone": ozone,
            }

            try:
                result = coordinator.run(values)

                st.header(result["prediction"]["label"])
                st.metric(
                    "Predicted AQI category",
                    result["prediction"]["label"],
                )
                st.caption(
                    "This is an experimental ML category prediction, "
                    "not an official AQI calculation."
                )

                st.write(result["location"]["message"])

                st.markdown("### Pollutant analysis")
                for item in result["analysis"]["findings"]:
                    st.write(f"• {item}")

                st.markdown("### Health recommendations")
                for item in result["recommendations"]:
                    st.write(f"• {item}")

                if result["analysis"]["alerts"]:
                    st.warning(
                        "Pollutant alerts: "
                        + "; ".join(result["analysis"]["alerts"])
                    )
                else:
                    st.success(
                        "No project-defined pollutant alert thresholds crossed."
                    )

            except Exception as exc:
                st.error(f"Manual prediction failed: {exc}")
        else:
            st.write(
                "Adjust the pollutant values and click "
                "**Predict manually**."
            )


# ==================================================
# MODE 2: AUTOMATIC AIR QUALITY
# ==================================================
with automatic_tab:
    st.subheader("Automatic air-quality readings")

    st.write(
        "Use your browser location or choose a supported city "
        "to retrieve readings from the air-quality API."
    )

    selected_city = st.selectbox(
        "Choose a city",
        list(CITY_COORDINATES.keys()),
        key="automatic_city",
    )

    use_browser_location = st.checkbox(
        "Use my browser location instead",
        value=False,
    )

    coordinates = None

    if use_browser_location:
        try:
            geo = streamlit_geolocation()

            if geo and geo.get("latitude") is not None and geo.get("longitude") is not None:
                coordinates = (
                    float(geo["latitude"]),
                    float(geo["longitude"]),
                )
                st.success(
                    f"Browser coordinates: "
                    f"{coordinates[0]:.5f}, {coordinates[1]:.5f}"
                )
            else:
                st.info(
                    "Allow location access in your browser. "
                    "If it is unavailable, uncheck the box and select a city."
                )
        except Exception as exc:
            st.warning(f"Browser location is unavailable: {exc}")

    run_automatic = st.button(
        "Get automatic air quality",
        type="primary",
        use_container_width=True,
        key="automatic_predict_button",
    )

    if run_automatic:
        with st.spinner("Retrieving air-quality data..."):
            try:
                city_for_query = (
                    "Browser location"
                    if coordinates is not None
                    else selected_city
                )

                result = coordinator.run_automatic(
                    city_for_query,
                    coordinates=coordinates,
                )

                st.success("Air-quality data retrieved successfully.")

                st.markdown("### API-provided AQI")

                api_aqi = result.get("api_aqi", {})
                us_aqi = api_aqi.get("us")
                european_aqi = api_aqi.get("european")

                aqi_col1, aqi_col2 = st.columns(2)

                aqi_col1.metric(
                    "US AQI",
                    us_aqi if us_aqi is not None else "Unavailable",
                )
                aqi_col2.metric(
                    "European AQI",
                    european_aqi if european_aqi is not None else "Unavailable",
                )

                st.caption(
                    f"Source: {result.get('source', 'Air-quality API')} | "
                    f"Time: {result.get('timestamp', 'Unavailable')}"
                )

                live = result["pollutants"]

                st.markdown("### Pollutant readings")

                p1, p2, p3 = st.columns(3)
                p1.metric("PM2.5 (µg/m³)", f"{live['pm25']:.2f}")
                p2.metric("PM10 (µg/m³)", f"{live['pm10']:.2f}")
                p3.metric("NO₂ (µg/m³)", f"{live['no2']:.2f}")

                p4, p5, p6 = st.columns(3)
                p4.metric("SO₂ (µg/m³)", f"{live['so2']:.2f}")
                p5.metric(
                    "CO (µg/m³)",
                    f"{live.get('co_ug_m3', live['co']):.2f}",
                )
                p6.metric("Ozone (µg/m³)", f"{live['ozone']:.2f}")

                if live.get("aod") is not None:
                    st.metric("Aerosol Optical Depth", f"{live['aod']:.3f}")

                st.markdown("### Project ML prediction")
                st.subheader(result["prediction"]["label"])
                st.caption(
                    "This is a separate prediction from the project's "
                    "Random Forest model, not the API-provided AQI. "
                    "The model has not yet been validated on live API readings."
                )

                st.markdown("### Pollutant analysis")
                for item in result["analysis"]["findings"]:
                    st.write(f"• {item}")

                st.markdown("### Health recommendations")
                for item in result["recommendations"]:
                    st.write(f"• {item}")

                if result["analysis"]["alerts"]:
                    st.warning(
                        "Project threshold alerts: "
                        + "; ".join(result["analysis"]["alerts"])
                    )
                else:
                    st.success(
                        "No project-defined pollutant alert thresholds crossed."
                    )

            except Exception as exc:
                st.error(
                    f"Could not retrieve or process air-quality data: {exc}"
                )
                st.info(
                    "Check your internet connection, API response, "
                    "and coordinator code, then try again."
                )


# ==================================================
# MODE 3: DATASET EXPLORER
# ==================================================
with dataset_tab:
    st.subheader("Real dataset preview")

    st.write(
        f"Rows: {len(df):,} | Columns: {len(df.columns)}"
    )

    st.dataframe(
        df.head(100),
        use_container_width=True,
    )

    if "AQI_Bucket" in df.columns:
        st.markdown("### AQI category distribution")

        category_order = [
            "Good",
            "Satisfactory",
            "Moderate",
            "Poor",
            "Very Poor",
            "Severe",
        ]

        category_counts = (
            df["AQI_Bucket"]
            .value_counts()
            .reindex(category_order, fill_value=0)
        )

        st.bar_chart(category_counts)

        st.markdown("### Missing values")
        missing_counts = df.isna().sum()
        missing_counts = missing_counts[missing_counts > 0]

        if not missing_counts.empty:
            st.dataframe(
                missing_counts.rename("Missing values"),
                use_container_width=True,
            )
        else:
            st.success("No missing values found.")


# ==================================================
# MODE 4: ABOUT THE PROJECT
# ==================================================
with about_tab:
    st.markdown(
        """
        ## Project goal

        Demonstrate an AI-based air-quality prediction and analysis workflow
        using historical Indian city air-quality data.

        ## Specialist agents

        - **Location Agent:** identifies a selected city and its coordinates.
        - **Validation Agent:** checks pollutant input values.
        - **Prediction Agent:** predicts one of six AQI categories.
        - **Analysis Agent:** identifies pollutant findings and alerts.
        - **Recommendation Agent:** provides suggestions based on analysis.
        - **Coordinator Agent:** coordinates the specialist agents.

        ## Data sources

        - Historical dataset: Air Quality Data in India, 2015–2020.
        - Automatic readings: Open-Meteo Air Quality API.

        ## Important limitations

        - The model's category prediction is experimental and is not an
          official AQI calculation.
        - Historical readings may have missing values.
        - API estimates may differ from nearby monitoring-station readings.
        - Project-defined alert thresholds are illustrative and should not
          be treated as official health standards.
        """
    )
