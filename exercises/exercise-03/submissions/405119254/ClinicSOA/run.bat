@echo off
cd /d "%~dp0"
start "Patient Service" /D "%~dp0patient_service" cmd /k py -m uvicorn main:app --port 8001
start "Doctor Service" /D "%~dp0doctor_service" cmd /k py -m uvicorn main:app --port 8002
start "Notification Service" /D "%~dp0notification_service" cmd /k py -m uvicorn main:app --port 8003
start "Appointment Service" /D "%~dp0appointment_service" cmd /k node server.js
