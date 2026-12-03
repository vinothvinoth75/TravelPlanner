
import asyncio
import json

from dotenv import load_dotenv

load_dotenv()

from app.core.travel_planner import plan_trip


async def main():

    result = await plan_trip(

        from_city="Chennai",

        destination="Goa",

        flight_date="2027-01-15",

        time_preference="morning",

        check_in="2027-01-15",

        check_out="2027-01-18",

        guests=2,

        budget=6000
    )

    print("\n========== FINAL TRIP RESULT ==========")

    print(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        )
    )


if __name__ == "__main__":
    asyncio.run(main())
