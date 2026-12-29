from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from database import connect

app = FastAPI(title="Patient Service")
with connect() as db:
    db.execute("CREATE TABLE IF NOT EXISTS patients (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, phone TEXT NOT NULL)")

class Patient(BaseModel):
    name: str
    phone: str

@app.post("/patients", status_code=201)
def add_patient(patient: Patient):
    if not patient.name.strip() or not patient.phone.strip():
        raise HTTPException(400, "Name and phone are required")
    with connect() as db:
        cursor = db.execute("INSERT INTO patients(name, phone) VALUES (?, ?)", (patient.name, patient.phone))
        return {"id": cursor.lastrowid, **patient.model_dump()}

@app.get("/patients")
def get_patients():
    with connect() as db:
        return [dict(row) for row in db.execute("SELECT * FROM patients")]

@app.get("/patients/{patient_id}")
def get_patient(patient_id: int):
    with connect() as db:
        row = db.execute("SELECT * FROM patients WHERE id=?", (patient_id,)).fetchone()
        if row is None:
            raise HTTPException(404, "Patient not found")
        return dict(row)

@app.put("/patients/{patient_id}")
def update_patient(patient_id: int, patient: Patient):
    if not patient.name.strip() or not patient.phone.strip():
        raise HTTPException(400, "Name and phone are required")
    with connect() as db:
        result = db.execute("UPDATE patients SET name=?, phone=? WHERE id=?", (patient.name, patient.phone, patient_id))
        if not result.rowcount:
            raise HTTPException(404, "Patient not found")
        return {"id": patient_id, **patient.model_dump()}
