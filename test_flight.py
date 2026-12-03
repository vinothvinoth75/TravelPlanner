
from app.tools.flight_tools import search_flights

result = search_flights(
    from_city="Chennai",
    to_city="Goa",
    travel_date="2027-02-15",
    time_preference="morning"
)

print(result)
