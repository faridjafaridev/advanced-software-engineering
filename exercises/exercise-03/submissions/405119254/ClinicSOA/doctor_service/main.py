from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from database import connect

app = FastAPI(title="Doctor Service")
with connect() as db:
    db.execute("CREATE TABLE IF NOT EXISTS doctors (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, specialty TEXT NOT NULL)")
    db.execute("CREATE TABLE IF NOT EXISTS slots (doctor_id INTEGER NOT NULL, time TEXT NOT NULL, UNIQUE(doctor_id,time))")

class Doctor(BaseModel):
    name: str
    specialty: str
    available_slots: list[str]

@app.post("/doctors", status_code=201)
def add_doctor(doctor: Doctor):
    if not doctor.name.strip() or not doctor.specialty.strip():
        raise HTTPException(400, "Name and specialty are required")
    if not doctor.available_slots or any(len(t)!=5 or t[2]!=':' or not t.replace(':','').isdigit() or int(t[:2])>23 or int(t[3:])>59 for t in doctor.available_slots):
        raise HTTPException(400, "Invalid slots")
    with connect() as db:
        cursor = db.execute("INSERT INTO doctors(name,specialty) VALUES (?,?)", (doctor.name,doctor.specialty))
        doctor_id = cursor.lastrowid
        db.executemany("INSERT INTO slots VALUES (?,?)", [(doctor_id,t) for t in set(doctor.available_slots)])
        return {"id": doctor_id, **doctor.model_dump()}

@app.get("/doctors")
def get_doctors():
    with connect() as db:
        return [dict(row) for row in db.execute("SELECT * FROM doctors")]

@app.get("/doctors/{doctor_id}")
def get_doctor(doctor_id: int):
    with connect() as db:
        row = db.execute("SELECT * FROM doctors WHERE id=?", (doctor_id,)).fetchone()
        if row is None:
            raise HTTPException(404, "Doctor not found")
        return dict(row)

@app.get("/doctors/{doctor_id}/slots")
def get_slots(doctor_id: int):
    get_doctor(doctor_id)
    with connect() as db:
        return {"doctor_id":doctor_id,"available_slots":[r["time"] for r in db.execute("SELECT time FROM slots WHERE doctor_id=? ORDER BY time",(doctor_id,))]}
