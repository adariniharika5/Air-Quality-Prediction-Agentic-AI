CITY_COORDINATES = {
    "Visakhapatnam": (17.6868, 83.2185),
    "Anakapalle": (17.6913, 83.0039),
    "Hyderabad": (17.3850, 78.4867),
    "Vijayawada": (16.5062, 80.6480),
    "Delhi": (28.6139, 77.2090),
}

class LocationAgent:
    def describe(self, city):
        coords = CITY_COORDINATES.get(city)
        if not coords:
            return {"city": city, "coordinates": None, "message": f"Selected location: {city} (coordinates unavailable)."}
        return {"city": city, "coordinates": coords,
                "message": f"Selected location: {city} | Approx. coordinates: {coords[0]}, {coords[1]}."}
