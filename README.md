# AI Travel Planner

A beginner-friendly multi-agent travel planning application built with
**Python, FastAPI, Groq, React, and Server-Sent Events (SSE)**.

The application accepts a travel request, searches for matching flights
and hotels through specialist AI agents, calculates the trip cost in
Python, and retries searches when the combined cost exceeds the user's
budget.

> **Important:** The current flight and hotel records are fictional
> sample data stored in JSON files. They are for development and testing
> only, not real-time travel offers or bookable inventory.

## 1. Features

-   Search for flights using departure city, destination, date, and
    departure-time preference.
-   Search for hotels using location, check-in/check-out dates, and
    guest count.
-   Use separate Flight and Hotel specialist agents.
-   Use Groq tool calling through a reusable `Agent` class.
-   Run Flight and Hotel specialist searches concurrently.
-   Validate the JSON responses returned by specialist agents.
-   Calculate trip cost and check the budget using Python.
-   Retry cheaper searches up to two times when the trip exceeds the
    budget.
-   Stream agent activity and progress to the React frontend using SSE.
-   Apply a `MAX_STEPS` limit to each agent to prevent unbounded
    tool-call loops.
-   No database is required; sample records are stored in JSON files.

## 2. Architecture

``` mermaid
flowchart TD
    U[User] --> FE[React Frontend]
    FE -->|POST /plan-trip/stream| API[FastAPI Backend]
    API --> TP[Travel Planner - Python Orchestrator]

    TP -->|asyncio.gather| FA[Flight Agent]
    TP -->|asyncio.gather| HA[Hotel Agent]

    FA --> AT1[Agent Class - Groq Tool Calling]
    HA --> AT2[Agent Class - Groq Tool Calling]

    AT1 --> FT[Flight Search Tool]
    AT2 --> HT[Hotel Search Tool]

    FT --> FD[(flights.json)]
    HT --> HD[(hotels.json)]

    FA --> RV[Result Validator]
    HA --> RV

    RV --> BC[Python Budget Calculator]
    BC -->|Over budget: retry up to 2 times| TP
    BC -->|Final result| API

    TP -.->|SSE progress events| FE
    API -->|Final result event| FE
    FE --> UI[Display Flight, Hotel, Cost and Budget]
```

### Architecture explanation

1.  **React Frontend:** Collects travel details and displays the final
    plan and live agent activity.
2.  **FastAPI:** Receives the request and exposes the normal and
    streaming API endpoints.
3.  **Travel Planner:** Coordinates the specialist agents, validates
    their results, checks the budget, and manages retries.
4.  **Flight Agent:** Uses its flight-search tool to find matching
    flights.
5.  **Hotel Agent:** Uses its hotel-search tool to find matching hotels.
6.  **Agent Class:** Connects to Groq and handles model responses and
    tool calls. Each agent has its own instructions, tools, and maximum
    step count.
7.  **JSON sample data:** Supplies the fictional flight and hotel
    records used by the search tools.
8.  **Result Validator:** Checks that specialist responses contain the
    expected JSON structure and a valid non-negative price.
9.  **Budget Calculator:** Adds flight and hotel costs and compares the
    total with the user's budget using Python.
10. **SSE:** Sends progress events to React while the planning request
    is running.

### Important supervisor distinction

The project contains an `supervisor_agent` configured with
`agentAsTool()` so it can delegate to specialist agents. In the current
frontend execution path, however, `plan_trip()` directly coordinates
`flight_agent_tool` and `hotel_agent_tool` using Python
`asyncio.gather()`. The separate LLM supervisor is not currently making
the live routing decision.

## 3. Technology stack

  Area                    Technology
  ----------------------- --------------------------
  Backend                 Python
  API                     FastAPI
  AI model provider       Groq
  Agent tool calling      Groq chat completions
  Async execution         asyncio
  Live progress           Server-Sent Events (SSE)
  Frontend                React + Vite
  Sample data             JSON files
  Environment variables   python-dotenv

## 4. Project structure

``` text
travel-planner/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   │
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── flight_agent.py
│   │   ├── hotel_agent.py
│   │   └── supervisor_agent.py
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── agent.py
│   │   └── travel_planner.py
│   │
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── flight_tools.py
│   │   └── hotel_tools.py
│   │
│   └── utils/
│       ├── __init__.py
│       ├── budget_calculator.py
│       └── result_validator.py
│
├── data/
│   ├── flights.json
│   └── hotels.json
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   └── App.css
│   └── package.json
│
├── .env
├── .gitignore
└── README.md
```

## 5. Requirements

-   Python 3.10 or newer (use a version supported by your installed
    dependencies).
-   Node.js and npm.
-   A Groq API key.

## 6. Backend setup

Open PowerShell in the project root.

### Create and activate a virtual environment

``` powershell
python -m venv venv
.\venv\Scripts\activate
```

### Install Python dependencies

``` powershell
pip install groq python-dotenv fastapi uvicorn pydantic
```

### Configure environment variables

Create a `.env` file in the project root:

``` env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-120b
```

Replace the placeholder with your actual Groq API key. Do not commit
`.env` to source control.

### Start the backend

From the project root, with the virtual environment activated:

``` powershell
uvicorn app.main:app --reload
```

The API will be available at:

-   API base: `http://127.0.0.1:8000`
-   Swagger documentation: `http://127.0.0.1:8000/docs`

## 7. Frontend setup

Open another terminal:

``` powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal, usually:

`http://localhost:5173`

The backend CORS configuration should allow `http://localhost:5173`.

## 8. API endpoints

### `POST /plan-trip`

Runs the travel planning process and returns the result after planning
finishes.

### `POST /plan-trip/stream`

Runs the same planning process and streams progress events to the
frontend using Server-Sent Events.

Example request body (adjust values to match the sample JSON data):

``` json
{
  "from_city": "Chennai",
  "destination": "Goa",
  "flight_date": "2027-01-15",
  "time_preference": "morning",
  "check_in": "2027-01-15",
  "check_out": "2027-01-18",
  "guests": 2,
  "budget": 10000
}
```

## 9. Planning workflow

1.  The user submits travel details and a budget.
2.  FastAPI passes the request to `plan_trip()`.
3.  The Python orchestrator creates a flight-search request and a
    hotel-search request.
4.  Flight Agent and Hotel Agent run concurrently.
5.  Each specialist uses only its own search tool and JSON sample data.
6.  The specialist results are parsed and validated.
7.  Python calculates the combined cost.
8.  If the cost exceeds the budget, the planner requests cheaper
    options, up to two retries.
9.  The planner returns the selected options, cost breakdown, budget
    result, and retry count.
10. SSE events update the frontend during the process.

## 10. Agent safety limits

Each agent is configured with a `max_steps` value. The agent stops and
raises an error if it exceeds that limit.

Specialist tools are isolated:

-   Flight Agent receives flight-search tools.
-   Hotel Agent receives hotel-search tools.
-   Supervisor Agent receives the specialist agents as tools.

The Python budget calculator, not the LLM, performs the cost addition
and budget comparison.

## 11. Budget calculation

The current implementation calculates:

``` text
Total trip cost = Flight price + Hotel total price
```

It compares the total with the supplied budget. If the total is greater
than the budget, it retries searches up to two times.

**Pricing assumption:** The current sample flight `price` is treated as
the complete flight cost in the budget calculation. If the stored flight
price represents a per-passenger fare, the application must multiply it
by the number of passengers before calculating the total. Hotel guest
count and flight passenger count should be modeled separately if they
can differ.

## 12. Current limitations

-   Flight and hotel records are fictional JSON sample data.
-   No external airline or hotel inventory is connected.
-   No booking or payment is performed.
-   The current retry approach is a basic strategy and may not discover
    the globally cheapest flight-and-hotel combination.
-   The current frontend path uses Python orchestration directly; the
    separately configured LLM supervisor is not yet the live request
    router.
-   Specialist output validation checks structure and price, but
    production code should also verify returned IDs and prices against
    the original search-tool results.

## 13. Future improvements

-   Connect real flight and hotel search providers.
-   Integrate the LLM Supervisor into the live request-routing path.
-   Add robust validation of dates, passenger counts, and returned
    inventory IDs.
-   Improve retry logic to compare multiple flight-and-hotel
    combinations.
-   Add unit and integration tests.
-   Add cancellation and timeout handling for external services.
-   Add booking only after integrating a trusted booking provider and an
    explicit user confirmation step.

## 14. Security

-   Keep the Groq API key in `.env`.
-   Never commit `.env` or expose API keys in frontend code.
-   Keep `venv/`, `__pycache__/`, and generated files out of source
    control.
-   Validate all user input on the backend.

------------------------------------------------------------------------

**Project purpose:** A learning project demonstrating multi-agent
coordination, tool calling, asynchronous execution, budget evaluation,
and live progress updates.
