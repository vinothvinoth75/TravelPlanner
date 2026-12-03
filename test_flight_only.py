
import asyncio

from dotenv import load_dotenv

load_dotenv()

from app.agents.supervisor_agent import supervisor_agent


async def main():

    request = """
    I want to find a flight.

    Departure city: Chennai
    Destination: Goa
    Travel date: 2027-01-15
    Preferred departure time: Morning

    Find the cheapest matching flight.

    I do not need a hotel.
    """

    result = await supervisor_agent.run(request)

    print("\n========== FLIGHT-ONLY RESULT ==========")

    print(result)


if __name__ == "__main__":
    asyncio.run(main())
