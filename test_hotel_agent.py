
import asyncio

from dotenv import load_dotenv

load_dotenv()

from app.agents.hotel_agent import hotel_agent


async def main():

    request = """
    Find a hotel for my trip.

    Location: Goa
    Check-in date: 2027-01-15
    Check-out date: 2027-01-18
    Number of guests: 2

    Find the cheapest matching hotel.
    """

    result = await hotel_agent.run(request)

    print("\nHotel Agent Result:")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
