
import asyncio

from dotenv import load_dotenv

load_dotenv()

from app.agents.flight_agent import flight_agent


async def main():

    request = """
    Find a morning flight.

    Departure city: Chennai
    Destination: Goa
    Travel date: 2027-01-15
    """

    result = await flight_agent.run(request)

    print("\nFlight Agent Result:")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
