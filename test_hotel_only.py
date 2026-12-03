
import asyncio

from dotenv import load_dotenv

load_dotenv()

from app.agents.supervisor_agent import supervisor_agent


async def main():

    request = """
    I need a hotel in Goa.

    Check-in date: 2027-01-15
    Check-out date: 2027-01-18
    Number of guests: 2

    Find the cheapest matching hotel.

    I do not need a flight.
    """

    result = await supervisor_agent.run(request)

    print("\n========== HOTEL-ONLY RESULT ==========")

    print(result)


if __name__ == "__main__":
    asyncio.run(main())
