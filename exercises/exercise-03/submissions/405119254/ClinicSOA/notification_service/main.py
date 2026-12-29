from fastapi import FastAPI
from pydantic import BaseModel
from database import connect

app = FastAPI(title="Notification Service")
with connect() as db:
    db.execute("CREATE TABLE IF NOT EXISTS notifications (id INTEGER PRIMARY KEY AUTOINCREMENT, appointment_id INTEGER, message TEXT)")

class Notification(BaseModel):
    appointment_id: int
    message: str

@app.post("/notifications", status_code=201)
def add_notification(notification: Notification):
    with connect() as db:
        cursor = db.execute("INSERT INTO notifications(appointment_id,message) VALUES (?,?)",(notification.appointment_id,notification.message))
        print(notification.message)
        return {"id":cursor.lastrowid, **notification.model_dump()}

@app.get("/notifications")
def get_notifications():
    with connect() as db:
        return [dict(row) for row in db.execute("SELECT * FROM notifications")]
