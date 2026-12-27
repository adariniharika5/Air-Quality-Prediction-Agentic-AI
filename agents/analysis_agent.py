class AnalysisAgent:
    """Project alert thresholds; these are illustrative and are not regulatory standards."""
    THRESHOLDS = {"PM2.5": ("pm25", 100), "PM10": ("pm10", 150),
                  "NO2": ("no2", 100), "SO2": ("so2", 80), "CO": ("co", 10)}

    def analyze(self, values):
        alerts, findings = [], []
        for pollutant, (key, threshold) in self.THRESHOLDS.items():
            value = float(values[key])
            findings.append(f"{pollutant}: {value:g} (demo alert threshold: {threshold:g})")
            if value > threshold:
                alerts.append(f"{pollutant} reading {value:g} exceeds demo threshold {threshold:g}")
        if not alerts:
            findings.append("No configured alert thresholds were exceeded.")
        return {"alerts": alerts, "findings": findings}
