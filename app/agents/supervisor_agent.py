
from app.core.agent import Agent, agentAsTool

from app.agents.flight_agent import flight_agent
from app.agents.hotel_agent import hotel_agent


# Convert Flight Agent into a tool
flight_agent_tool = agentAsTool(
    agent=flight_agent,
    description="""
    Delegate flight search tasks to the Flight Agent.
    Provide departure city, destination, travel date,
    preferred departure time and maximum price.
    """
)


# Convert Hotel Agent into a tool
hotel_agent_tool = agentAsTool(
    agent=hotel_agent,
    description="""
    Delegate hotel search tasks to the Hotel Agent.
    Provide destination, check-in date, check-out date,
    number of guests and maximum price.
    """
)


# Supervisor tools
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
    2. Identify whether flights, hotels or both are needed.
    3. Delegate flight tasks to flight_agent.
    4. Delegate hotel tasks to hotel_agent.
    5. If both are needed, call both agents in the same response.
    6. For flight-only requests, call only flight_agent.
    7. For hotel-only requests, call only hotel_agent.
    8. Never search for flights or hotels yourself.
    9. Never invent travel information or prices.
    10. Return specialist results clearly.
    """,

    tools=supervisor_tools,

    max_steps=5
)
