from pathlib import Path

import httpx
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

PORT = 8501
SETTLEMENT_SERVICE = "http://127.0.0.1:8502"

STATIC = Path(__file__).parent / "static"

app = FastAPI(title="Trip expenses")
app.mount("/static", StaticFiles(directory=STATIC))

people = []
expenses = []


class Person(BaseModel):
    name: str = Field(min_length=1, max_length=30)


class Expense(BaseModel):
    title: str = Field(min_length=1, max_length=60)
    amount: int = Field(gt=0, le=10**12)
    paid_by: str
    shared_by: list[str] = Field(min_length=1)


@app.get("/", include_in_schema=False)
def page():
    return FileResponse(STATIC / "index.html")


@app.get("/trip")
def get_trip():
    return {"people": people, "expenses": expenses}


@app.delete("/trip", status_code=204)
def clear_trip():
    people.clear()
    expenses.clear()


@app.post("/people", status_code=201)
def add_person(person: Person):
    name = person.name.strip()
    if not name:
        raise HTTPException(400, "name cannot be empty")
    if name in people:
        raise HTTPException(409, f"{name} is already on this trip")
    people.append(name)
    return get_trip()


@app.post("/expenses", status_code=201)
def add_expense(expense: Expense):
    for name in [expense.paid_by, *expense.shared_by]:
        if name not in people:
            raise HTTPException(400, f"{name} is not on this trip")
    if len(set(expense.shared_by)) != len(expense.shared_by):
        raise HTTPException(400, "a person is listed twice in shared_by")
    expenses.append(expense.model_dump())
    return get_trip()


@app.get("/settlement")
def get_settlement():
    try:
        response = httpx.post(f"{SETTLEMENT_SERVICE}/settle", json=get_trip(), timeout=5)
        response.raise_for_status()
    except httpx.HTTPError:
        raise HTTPException(503, "the settlement service is not available")
    return response.json()


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=PORT)
