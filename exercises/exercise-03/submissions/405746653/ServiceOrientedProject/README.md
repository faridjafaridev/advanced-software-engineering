# Service Oriented Order Management System

## Project Description

This project is a simple Service-Oriented Application consisting of two independent services implemented using different programming languages.

## Services

### 1. Order Service
- Programming Language: Python
- Framework: Flask
- Port: 5000
- Creates and stores orders.
- Sends pricing requests to the Pricing Service.

### 2. Pricing Service
- Programming Language: JavaScript
- Framework: Express
- Port: 3000
- Calculates the total price.
- Applies a 10% discount.

## Communication

The two services communicate through HTTP requests using JSON data.

The Order Service sends product price and quantity to the Pricing Service and receives the final price.

## How to Run

### Order Service

Install dependencies:

`python -m pip install -r requirements.txt`

Run:

`python app.py`

### Pricing Service

Install dependencies:

`npm install`

Run:

`node app.js`

## API Endpoints

| Service | Method | Endpoint |
|---|---|---|
| Order | POST | /orders |
| Order | GET | /orders |
| Pricing | POST | /calculate |

## Technologies
- Python
- JavaScript
- Flask
- Express
- REST API
- HTTP
- JSON

## Conclusion

This project demonstrates communication between two independent services developed using different programming languages.