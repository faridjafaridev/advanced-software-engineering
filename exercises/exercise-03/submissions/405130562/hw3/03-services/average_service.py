from statistics import mean

import uvicorn
from fastapi import FastAPI, HTTPException, Query

app = FastAPI()


@app.get("/average")
def average(score: list[int] = Query()):
    if not score or any(x < 0 or x > 20 for x in score):
        raise HTTPException(400, "Use scores from 0 to 20")
    return {"average": mean(score)}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
