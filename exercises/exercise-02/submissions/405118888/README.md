نام و نام خانوادگی: یلدا شعبانی

شماره‌ی دانشجویی: 405118888

زبان برنامه‌نویسی و نسخه: Python 3.13, FastAPI

روش اجرای برنامه: در بخش Run توضیح داده شده است.

# Trip planner

A web service for planning trips, built with the FastAPI framework. Each trip has a list of stops, and the service adds up the nights. The web page shows every trip as a boarding pass.

The page works offline. Everything it needs is in `static/`, and `static/CREDITS.md` lists where the ticket, fonts, icons and airport codes come from. For a city that isn't in `airports.json`, the page shows the first three letters of its name.

| Request | What it does |
|---|---|
| `GET /trips` | all trips |
| `POST /trips` | add a trip: `{"name": "Nowruz"}` |
| `GET /trips/{id}` | one trip |
| `DELETE /trips/{id}` | delete a trip |
| `POST /trips/{id}/stops` | add a stop: `{"city": "Shiraz", "nights": 3}` |

Trips are kept in memory, so they are gone after a restart.

## Run

```bash
python -m pip install -r requirements.txt
python -m uvicorn app:app --port 8201
```

- Web page: http://127.0.0.1:8201
- Documentation made by the framework: http://127.0.0.1:8201/docs
