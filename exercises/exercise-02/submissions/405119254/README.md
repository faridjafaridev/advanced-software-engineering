# Exercise 02 - Submission

**Student ID:** 405119254

## Part 1 - Software Component

A discount calculation component implemented in Python.

Features:
- Calculates discount amount.
- Calculates final price.
- Validates input values.

To run:
1. Open the Exercise1 folder.
2. Run: python main.py

## Part 2 - Standard Component Model

Implementation using a standard component model (COM) will be added.

## Part 3 - Service-Oriented Architecture (SOA)

This part contains two independent services:

- Product Service: Implemented in Python using FastAPI.
- Order Service: Implemented in JavaScript using Node.js and Express.

The Order Service communicates with the Product Service through HTTP requests and JSON responses.

To run the Product Service:
1. Open Exercise3/product_service.
2. Install dependencies: pip install -r requirements.txt
3. Run: python -m uvicorn main:app --reload --port 8000

To run the Order Service:
1. Open another terminal.
2. Open Exercise3/order_service.
3. Run: npm install
4. Run: npm start

The services use sample product data, and orders are stored in memory for demonstration purposes.
