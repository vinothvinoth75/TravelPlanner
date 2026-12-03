
import asyncio
import json

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.core.travel_planner import plan_trip


app = FastAPI(
    title="AI Travel Planner API",
    description="Multi-Agent Travel Planning System using Groq",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TravelRequest(BaseModel):
    from_city: str
    destination: str
    flight_date: str
    time_preference: str = "any"
    check_in: str
    check_out: str
    guests: int = Field(gt=0)
    budget: float = Field(gt=0)


@app.get("/")
def home():
    return {
        "message": "AI Travel Planner API is running"
    }


# Existing normal API endpoint
@app.post("/plan-trip")
async def create_trip(request: TravelRequest):

    result = await plan_trip(
        from_city=request.from_city,
        destination=request.destination,
        flight_date=request.flight_date,
        time_preference=request.time_preference,
        check_in=request.check_in,
        check_out=request.check_out,
        guests=request.guests,
        budget=request.budget
    )

    return result


# New live streaming endpoint
@app.post("/plan-trip/stream")
async def create_trip_stream(request: TravelRequest):

    async def event_generator():

        queue = asyncio.Queue()

        async def publish_event(event):
            await queue.put(event)

        async def run_planner():

            try:
                result = await plan_trip(
                    from_city=request.from_city,
                    destination=request.destination,
                    flight_date=request.flight_date,
                    time_preference=request.time_preference,
                    check_in=request.check_in,
                    check_out=request.check_out,
                    guests=request.guests,
                    budget=request.budget,
                    event_callback=publish_event
                )

                await publish_event({
                    "type": "final_result",
                    "data": result
                })

            except Exception as error:

                await publish_event({
                    "type": "error",
                    "message": str(error)
                })

            finally:
                await queue.put(None)

        # Start trip planning in the background.
        task = asyncio.create_task(run_planner())

        try:
            while True:

                event = await queue.get()

                if event is None:
                    break

                yield f"data: {json.dumps(event, default=str)}\n\n"

        finally:
            if not task.done():
                task.cancel()
                await asyncio.gather(task, return_exceptions=True)


    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )
