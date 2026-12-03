
import json
from pathlib import Path


DATA_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "flights.json"
)


def search_flights(
    from_city: str,
    to_city: str,
    travel_date: str,
    time_preference: str = "any",
    max_price: float = None
):

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        flights = json.load(file)

    results = []

    for flight in flights:

        if flight["from"].lower() != from_city.lower():
            continue

        if flight["to"].lower() != to_city.lower():
            continue

        if flight["date"] != travel_date:
            continue

        if max_price is not None and flight["price"] > max_price:
            continue

        departure_hour = int(flight["departure"].split(":")[0])

        if time_preference == "morning" and not (5 <= departure_hour < 12):
            continue

        if time_preference == "afternoon" and not (12 <= departure_hour < 17):
            continue

        if time_preference == "evening" and not (17 <= departure_hour < 22):
            continue

        results.append(flight)

    results.sort(key=lambda flight: flight["price"])

    return {
        "count": len(results),
        "flights": results
    }
