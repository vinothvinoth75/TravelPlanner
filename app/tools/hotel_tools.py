
import json
from pathlib import Path


DATA_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "hotels.json"
)


def search_hotels(
    location: str,
    check_in: str,
    check_out: str,
    guests: int,
    max_price: float = None
):

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        hotels = json.load(file)

    results = []

    for hotel in hotels:

        if hotel["location"].lower() != location.lower():
            continue

        if hotel["check_in"] != check_in:
            continue

        if hotel["check_out"] != check_out:
            continue

        if hotel["guests"] < guests:
            continue

        if max_price is not None:
            if hotel["total_price"] > max_price:
                continue

        results.append(hotel)

    results.sort(
        key=lambda hotel: hotel["total_price"]
    )

    return {
        "count": len(results),
        "hotels": results
    }
