"""Optional live-data integration placeholder.

The current project intentionally does not pretend to fetch live pollution readings.
Connect a trusted provider here only after obtaining an API endpoint/key and reviewing its terms.
"""
def get_air_quality(city="Visakhapatnam"):
    return {
        "available": False,
        "city": city,
        "message": "Live data is not configured. Enter readings manually in the app."
    }
