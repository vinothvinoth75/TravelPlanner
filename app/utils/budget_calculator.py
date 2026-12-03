
def calculate_trip_cost(
    flight_price: float,
    hotel_price: float
):
    """
    Calculate the combined flight and hotel cost.
    """

    total_cost = flight_price + hotel_price

    return {
        "flight_cost": flight_price,
        "hotel_cost": hotel_price,
        "total_cost": total_cost
    }


def check_budget(
    total_cost: float,
    budget: float
):
    """
    Check whether the total trip cost is within budget.
    """

    difference = budget - total_cost

    return {
        "budget": budget,
        "total_cost": total_cost,
        "within_budget": total_cost <= budget,
        "remaining_budget": max(difference, 0),
        "amount_over_budget": max(-difference, 0)
    }
