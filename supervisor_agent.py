
from app.core.agent import Agent, agentAsTool

from app.agents.flight_agent import flight_agent
from app.agents.hotel_agent import hotel_agent


# Convert Flight Agent into a tool
flight_agent_tool = agentAsTool(
    agent=flight_agent,
    description="""
    Delegate flight search tasks to the Flight Agent.

    Provide:
    - Departure city
    - Destination
    - Travel date
    - Preferred departure time
    - Maximum price if available
    """
)


# Convert Hotel Agent into a tool
hotel_agent_tool = agentAsTool(
    agent=hotel_agent,
    description="""
    Delegate hotel search tasks to the Hotel Agent.

    Provide:
    - Destination
    - Check-in date
    - Check-out date
    - Number of guests
    - Maximum price if available
    """
)


# Supervisor can access only these two specialist tools
supervisor_tools = [
    flight_agent_tool,
    hotel_agent_tool
]


# Create Supervisor Agent
supervisor_agent = Agent(

    name="supervisor_agent",

    instructions="""
    You are the Supervisor Agent of a Travel Planning System.

    Your responsibilities:

    1. Understand the customer's travel request.

    2. Identify whether the customer needs:
       - Flights only
       - Hotels only
       - Both flights and hotels

    3. Delegate flight-related tasks to flight_agent.

    4. Delegate hotel-related tasks to hotel_agent.

    5. If the customer requests both flights and hotels,
       call both specialist agents in the same response
       so they can execute in parallel.

    6. If the customer requests only a flight,
       call only flight_agent.

    7. If the customer requests only a hotel,
       call only hotel_agent.

    8. Never search for flights or hotels yourself.

    9. Never invent flight or hotel information.

    10. Return the specialist results clearly.

    You are responsible for coordinating the specialists.
    You do not have direct access to their search tools.
    """,

    tools=supervisor_tools,

    max_steps=5
)
