
from app.core.agent import Agent
from app.tools.flight_tools import search_flights


flight_tools = [
    {
        "definition": {
            "type": "function",
            "function": {
                "name": "search_flights",
                "description": "Search available flights using departure city, destination, date, time preference and optional maximum price.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "from_city": {
                            "type": "string"
                        },
                        "to_city": {
                            "type": "string"
                        },
                        "travel_date": {
                            "type": "string",
                            "description": "Travel date in YYYY-MM-DD format"
                        },
                        "time_preference": {
                            "type": "string",
                            "enum": [
                                "morning",
                                "afternoon",
                                "evening",
                                "any"
                            ]
                        },
                        "max_price": {
                            "type": ["number", "null"]
                        }
                    },
                    "required": [
                        "from_city",
                        "to_city",
                        "travel_date",
                        "time_preference",
                        "max_price"
                    ],
                    "additionalProperties": False
                }
            }
        },
        "handler": search_flights
    }
]



flight_agent = Agent(
    name="flight_agent",

    instructions="""
    You are a Flight Specialist Agent.

    Your responsibilities:
    1. Find flights matching the customer's requirements.
    2. Match departure city and destination.
    3. Match the requested travel date.
    4. Respect the preferred departure time.
    5. Find the cheapest matching flight.
    6. Use only the search_flights tool.
    7. Never invent flight information or prices.

    If no flight is available, return an empty flights list.

    If the Supervisor requests a cheaper option,
    search again using the provided maximum price.

    IMPORTANT:
    Return ONLY valid JSON.
    Do not include Markdown or explanations outside JSON.

    Use this structure:

    {
        "status": "success",
        "flight": {
            "flight_id": "FL001",
            "airline": "IndiGo",
            "from": "Chennai",
            "to": "Goa",
            "date": "2027-02-15",
            "departure": "06:00",
            "arrival": "08:00",
            "price": 4500
        }
    }

    If no matching flight is found, use:

    {
        "status": "not_found",
        "flight": null
    }

    Copy all flight details and prices from the tool result.
    """,

    tools=flight_tools,

    max_steps=5
)

