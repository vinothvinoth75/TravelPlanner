
import asyncio

from app.agents.supervisor_agent import (
    flight_agent_tool,
    hotel_agent_tool
)

from app.utils.result_validator import parse_agent_result

from app.utils.budget_calculator import (
    calculate_trip_cost,
    check_budget
)


async def send_event(event_callback, event):
    """Send an event when a frontend callback is available."""

    if event_callback:
        await event_callback(event)


async def search_travel_options(
    from_city,
    destination,
    flight_date,
    time_preference,
    check_in,
    check_out,
    guests,
    max_flight_price=None,
    max_hotel_price=None,
    event_callback=None
):

    flight_request = f"""
    Find the cheapest matching flight.

    Departure city: {from_city}
    Destination: {destination}
    Travel date: {flight_date}
    Preferred time: {time_preference}
    Maximum flight price: {max_flight_price}

    If a maximum price is provided, do not return a
    flight above that price.

    Return only the required structured JSON response.
    """

    hotel_request = f"""
    Find the cheapest matching hotel.

    Location: {destination}
    Check-in: {check_in}
    Check-out: {check_out}
    Guests: {guests}
    Maximum hotel total price: {max_hotel_price}

    If a maximum price is provided, do not return a
    hotel above that price.

    Return only the required structured JSON response.
    """

    # Tell the frontend both agents are starting.
    await send_event(event_callback, {
        "type": "agent_status",
        "agent": "flight",
        "status": "running",
        "message": "Searching for matching flights..."
    })

    await send_event(event_callback, {
        "type": "agent_status",
        "agent": "hotel",
        "status": "running",
        "message": "Searching for matching hotels..."
    })

    # Run both specialist agents concurrently.
    flight_result, hotel_result = await asyncio.gather(
        flight_agent_tool["handler"](
            request=flight_request,
            event_callback=event_callback
        ),
        hotel_agent_tool["handler"](
            request=hotel_request,
            event_callback=event_callback
        )
    )

    # Validate specialist responses.
    flight_data = parse_agent_result(
        flight_result,
        "flight"
    )

    hotel_data = parse_agent_result(
        hotel_result,
        "hotel"
    )

    # Send Flight Agent result status.
    await send_event(event_callback, {
        "type": "agent_status",
        "agent": "flight",
        "status": flight_data["status"],
        "message": (
            "Flight search completed."
            if flight_data["status"] == "success"
            else "No matching flight was found."
        )
    })

    # Send Hotel Agent result status.
    await send_event(event_callback, {
        "type": "agent_status",
        "agent": "hotel",
        "status": hotel_data["status"],
        "message": (
            "Hotel search completed."
            if hotel_data["status"] == "success"
            else "No matching hotel was found."
        )
    })

    return flight_data, hotel_data


async def plan_trip(
    from_city: str,
    destination: str,
    flight_date: str,
    time_preference: str,
    check_in: str,
    check_out: str,
    guests: int,
    budget: float,
    event_callback=None
):

    MAX_RETRIES = 2

    print("\n========== TRAVEL PLANNER STARTED ==========")

    # Supervisor receives the request.
    await send_event(event_callback, {
        "type": "supervisor_status",
        "status": "running",
        "message": "Supervisor received the travel request."
    })

    # Supervisor delegates tasks to specialist agents.
    await send_event(event_callback, {
        "type": "supervisor_status",
        "status": "running",
        "message": (
            "Assigning flight and hotel search tasks "
            "to specialist agents."
        )
    })

    # First search: Flight Agent and Hotel Agent run together.
    flight_data, hotel_data = await search_travel_options(
        from_city=from_city,
        destination=destination,
        flight_date=flight_date,
        time_preference=time_preference,
        check_in=check_in,
        check_out=check_out,
        guests=guests,
        event_callback=event_callback
    )

    # Supervisor receives specialist results.
    await send_event(event_callback, {
        "type": "supervisor_status",
        "status": "running",
        "message": "Supervisor received the specialist agent results."
    })

    # Stop if no matching flight is found.
    if flight_data["status"] == "not_found":

        await send_event(event_callback, {
            "type": "supervisor_status",
            "status": "not_found",
            "message": (
                "Trip planning stopped because "
                "no matching flight was found."
            )
        })

        return {
            "status": "not_found",
            "message": "No matching flight was found."
        }

    # Stop if no matching hotel is found.
    if hotel_data["status"] == "not_found":

        await send_event(event_callback, {
            "type": "supervisor_status",
            "status": "not_found",
            "message": (
                "Trip planning stopped because "
                "no matching hotel was found."
            )
        })

        return {
            "status": "not_found",
            "message": "No matching hotel was found."
        }

    flight = flight_data["flight"]
    hotel = hotel_data["hotel"]

    # Calculate the initial trip cost in Python.
    cost = calculate_trip_cost(
        flight_price=flight["price"],
        hotel_price=hotel["total_price"]
    )

    budget_result = check_budget(
        total_cost=cost["total_cost"],
        budget=budget
    )

    # Send initial budget check event.
    await send_event(event_callback, {
        "type": "budget_check",
        "total_cost": cost["total_cost"],
        "budget": budget,
        "within_budget": budget_result["within_budget"],
        "message": (
            f"Total cost ₹{cost['total_cost']} is within budget."
            if budget_result["within_budget"]
            else (
                f"Total cost ₹{cost['total_cost']} "
                f"exceeds budget ₹{budget}."
            )
        )
    })

    retry_count = 0

    # Retry if the trip exceeds the customer's budget.
    while (
        not budget_result["within_budget"]
        and retry_count < MAX_RETRIES
    ):

        retry_count += 1

        print(
            f"\n[Budget Retry] Attempt "
            f"{retry_count}/{MAX_RETRIES}"
        )

        await send_event(event_callback, {
            "type": "budget_retry",
            "retry_count": retry_count,
            "message": (
                f"Searching for cheaper options "
                f"(attempt {retry_count}/{MAX_RETRIES})..."
            )
        })

        # Calculate maximum allowed price for each specialist.
        max_flight_price = budget - hotel["total_price"]
        max_hotel_price = budget - flight["price"]

        print(f"Maximum flight price: {max_flight_price}")
        print(f"Maximum hotel price: {max_hotel_price}")

        # Ask both agents to search again.
        new_flight_data, new_hotel_data = await search_travel_options(
            from_city=from_city,
            destination=destination,
            flight_date=flight_date,
            time_preference=time_preference,
            check_in=check_in,
            check_out=check_out,
            guests=guests,
            max_flight_price=max_flight_price,
            max_hotel_price=max_hotel_price,
            event_callback=event_callback
        )

        # Use the new flight if a cheaper matching option is found.
        if new_flight_data["status"] == "success":
            flight = new_flight_data["flight"]

        # Use the new hotel if a cheaper matching option is found.
        if new_hotel_data["status"] == "success":
            hotel = new_hotel_data["hotel"]

        # Recalculate total cost.
        cost = calculate_trip_cost(
            flight_price=flight["price"],
            hotel_price=hotel["total_price"]
        )

        budget_result = check_budget(
            total_cost=cost["total_cost"],
            budget=budget
        )

        print(f"Updated trip cost: {cost['total_cost']}")

        # Send updated budget check event.
        await send_event(event_callback, {
            "type": "budget_check",
            "total_cost": cost["total_cost"],
            "budget": budget,
            "within_budget": budget_result["within_budget"],
            "message": (
                f"Total cost ₹{cost['total_cost']} is within budget."
                if budget_result["within_budget"]
                else (
                    f"Total cost ₹{cost['total_cost']} "
                    f"still exceeds budget ₹{budget}."
                )
            )
        })

    # Supervisor finishes planning.
    await send_event(event_callback, {
        "type": "supervisor_status",
        "status": "completed",
        "message": "Travel planning and budget evaluation completed."
    })

    return {
        "status": "success",
        "flight": flight,
        "hotel": hotel,
        "cost_breakdown": cost,
        "budget_result": budget_result,
        "retry_count": retry_count
    }
