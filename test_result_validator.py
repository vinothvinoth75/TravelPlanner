
from app.utils.result_validator import parse_agent_result


# Sample Flight Agent response
flight_response = """
{
    "status": "success",
    "flight": {
        "flight_id": "FL001",
        "airline": "IndiGo",
        "from": "Chennai",
        "to": "Goa",
        "date": "2027-01-15",
        "departure": "06:00",
        "arrival": "08:00",
        "price": 4500
    }
}
"""


# Sample Hotel Agent response
hotel_response = """
{
    "status": "success",
    "hotel": {
        "hotel_id": "HT004",
        "hotel_name": "Budget Stay Goa",
        "location": "Goa",
        "check_in": "2027-01-15",
        "check_out": "2027-01-18",
        "guests": 2,
        "total_price": 3000
    }
}
"""


flight = parse_agent_result(
    flight_response,
    "flight"
)

hotel = parse_agent_result(
    hotel_response,
    "hotel"
)


print("Flight price:", flight["flight"]["price"])

print("Hotel price:", hotel["hotel"]["total_price"])

print("\nBoth agent results validated successfully!")
