from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

STATIC = Path(__file__).parent / "static"

app = FastAPI(title="Trip planner")
app.mount("/static", StaticFiles(directory=STATIC))

# kept in memory, so the list is empty again after a restart
trips = {}
next_id = 1


class NewTrip(BaseModel):
    name: str = Field(min_length=1, max_length=60)


class Stop(BaseModel):
    city: str = Field(min_length=1, max_length=60)
    nights: int = Field(ge=1, le=60)


@app.get("/", include_in_schema=False)
def page():
    return FileResponse(STATIC / "index.html")


@app.get("/trips")
def list_trips():
    return [summary(trip) for trip in trips.values()]


@app.post("/trips", status_code=201)
def create_trip(new: NewTrip):
    global next_id
    trip = {"id": next_id, "name": new.name, "stops": []}
    trips[next_id] = trip
    next_id += 1
    return summary(trip)


@app.get("/trips/{trip_id}")
def get_trip(trip_id: int):
    return summary(find(trip_id))


@app.delete("/trips/{trip_id}", status_code=204)
def delete_trip(trip_id: int):
    find(trip_id)
    del trips[trip_id]


@app.post("/trips/{trip_id}/stops", status_code=201)
def add_stop(trip_id: int, stop: Stop):
    trip = find(trip_id)
    trip["stops"].append(stop.model_dump())
    return summary(trip)


def find(trip_id):
    if trip_id not in trips:
        raise HTTPException(404, "trip not found")
    return trips[trip_id]


def summary(trip):
    return {**trip, "total_nights": sum(stop["nights"] for stop in trip["stops"])}
