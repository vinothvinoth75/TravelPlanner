
from app.utils.budget_calculator import (
    calculate_trip_cost,
    check_budget
)


# Example flight and hotel prices
flight_price = 4500
hotel_price = 3000

# Calculate total trip cost
cost = calculate_trip_cost(
    flight_price=flight_price,
    hotel_price=hotel_price
)

print("Trip Cost:")
print(cost)


# Customer budget
budget = 6000

result = check_budget(
    total_cost=cost["total_cost"],
    budget=budget
)

print("\nBudget Result:")
print(result)
