
from app.core.agent import Agent
from app.tools.hotel_tools import search_hotels


hotel_tools = [
    {
        "definition": {
            "type": "function",
            "function": {
                "name": "search_hotels",
                "description": "Search hotels using location, check-in date, check-out date, guest count and optional maximum total price.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "location": {
                            "type": "string"
                        },
                        "check_in": {
                            "type": "string",
                            "description": "Check-in date in YYYY-MM-DD format"
                        },
                        "check_out": {
                            "type": "string",
                            "description": "Check-out date in YYYY-MM-DD format"
                        },
                        "guests": {
                            "type": "integer"
                        },
                        "max_price": {
                            "type": ["number", "null"]
                        }
                    },
                    "required": [
                        "location",
                        "check_in",
                        "check_out",
                        "guests",
                        "max_price"
                    ],
                    "additionalProperties": False
                }
            }
        },
        "handler": search_hotels
    }
]



hotel_agent = Agent(
    name="hotel_agent",

    instructions="""
    You are a Hotel Specialist Agent.

    Your responsibilities:
    1. Find hotels matching the customer's requirements.
    2. Match the requested location.
    3. Match check-in and check-out dates.
    4. Match the number of guests.
    5. Find the cheapest matching hotel.
    6. Use only the search_hotels tool.
    7. Never invent hotel information or prices.

    If no hotel is available, return an empty hotels list.

    If the Supervisor requests a cheaper option,
    search again using the provided maximum price.

    IMPORTANT:
    Return ONLY valid JSON.
    Do not include Markdown or explanations outside JSON.

    Use this structure:

    {
        "status": "success",
        "hotel": {
            "hotel_id": "HT001",
            "hotel_name": "Goa Beach Resort",
            "location": "Goa",
            "check_in": "2027-01-15",
            "check_out": "2027-01-18",
            "guests": 2,
            "total_price": 6000
        }
    }

    If no matching hotel is found, use:

    {
        "status": "not_found",
        "hotel": null
    }

    Copy all hotel details and prices from the tool result.
    """,

    tools=hotel_tools,

    max_steps=5
)

