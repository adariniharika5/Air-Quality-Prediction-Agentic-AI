class ValidationAgent:
    """Checks that pollutant inputs are numeric and within reasonable demo ranges."""

    RANGES = {
        "pm25": (0, 1000),
        "pm10": (0, 1500),
        "no2": (0, 1000),
        "so2": (0, 1000),
        "co": (0, 100),
        "ozone": (0, 1000),
    }

    def validate(self, data):
        errors = []

        for field, (low, high) in self.RANGES.items():
            if field not in data:
                errors.append(f"Missing field: {field}")
                continue

            try:
                value = float(data[field])
            except (TypeError, ValueError):
                errors.append(f"{field} must be numeric")
                continue

            if not low <= value <= high:
                errors.append(
                    f"{field} must be between {low} and {high}"
                )

        return errors