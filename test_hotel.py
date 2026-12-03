
from app.tools.hotel_tools import search_hotels

result = search_hotels(
    location="Goa",
    check_in="2027-01-15",
    check_out="2027-01-18",
    guests=2
)

print(result)
