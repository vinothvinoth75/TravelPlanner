
import asyncio

from dotenv import load_dotenv

# Load API key before importing agents
load_dotenv()

from app.agents.supervisor_agent import supervisor_agent


async def main():

    request = """
    I want to plan a trip.

    Departure city: Chennai
    Destination: Goa

    Flight date: 2027-01-15
    Preferred flight time: Morning

    Hotel check-in: 2027-01-15
    Hotel check-out: 2027-01-18

    Guests: 2

    Please find a flight and hotel.
    """

    result = await supervisor_agent.run(request)

    print("\n========== SUPERVISOR RESULT ==========")

    print(result)


if __name__ == "__main__":
    asyncio.run(main())
