# Library Management System

A service-oriented library management system developed using Python, FastAPI, and React.

## Project Architecture

The system consists of three independent services:

1. Book Service (Port 8001)
   - Manage books
   - Add, update, delete and search books
   - Check book availability

2. User Service (Port 8002)
   - Manage library users
   - Add, update, delete and search users

3. Borrowing Service (Port 8003)
   - Borrow books
   - Return books
   - Communicate with Book Service and User Service through REST APIs

## Technologies

- Python
- FastAPI
- REST API
- React
- Vite
- JavaScript
- CSS

## Installation

Install dependencies:

```bash
pip install -r requirements.txt

## Running the Backend Services

Run each service in a separate terminal.

### Book Service

```bash
cd book-service
uvicorn main:app --reload --port 8001

User Service
cd user-service
uvicorn main:app --reload --port 8002

Borrowing Service
cd borrowing-service
uvicorn main:app --reload --port 8003

Running the Frontend
cd frontend
npm install
npm run dev


API Documentation
- http://127.0.0.1:8001/docs
- http://127.0.0.1:8002/docs
- http://127.0.0.1:8003/docs