from .database import db
from .models import Service

SAMPLE_SERVICES = [
    {
        "name": "Air Conditioner Repair",
        "category": "HVAC",
        "description": "Inspection, cleaning, and repair of air conditioning units.",
        "base_price": 450000,
        "estimated_duration": 90,
        "is_available": True,
    },
    {
        "name": "Plumbing",
        "category": "Plumbing",
        "description": "Leak repair, pipe replacement, and general plumbing work.",
        "base_price": 300000,
        "estimated_duration": 60,
        "is_available": True,
    },
    {
        "name": "Electrical Repair",
        "category": "Electrical",
        "description": "Diagnosis and repair of common household electrical faults.",
        "base_price": 350000,
        "estimated_duration": 75,
        "is_available": True,
    },
    {
        "name": "Washing Machine Repair",
        "category": "Appliance",
        "description": "Repair of drum, motor, drainage, and control problems.",
        "base_price": 400000,
        "estimated_duration": 80,
        "is_available": True,
    },
    {
        "name": "Refrigerator Repair",
        "category": "Appliance",
        "description": "Cooling, compressor, and thermostat diagnosis and repair.",
        "base_price": 500000,
        "estimated_duration": 100,
        "is_available": True,
    },
]


def seed_services():
    """Insert missing sample services. Existing rows are never overwritten."""
    for item in SAMPLE_SERVICES:
        existing = db.session.scalar(
            db.select(Service).where(Service.name == item["name"])
        )
        if existing is None:
            db.session.add(Service(**item))
    db.session.commit()
