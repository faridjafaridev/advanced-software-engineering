# Exercise 3 - Service-Oriented Application

**Student Name:** Roya Moslemi

**Student Number:** 405746653

**Programming Languages:**
- Python
- JavaScript

**Project Description:**

This project implements a simple Service-Oriented Architecture (SOA) application consisting of two independent services developed using different programming languages.

**Services:**

1. **Order Service**
   - Developed with Python and Flask.
   - Runs on port 5000.
   - Receives order requests and communicates with the Pricing Service.

2. **Pricing Service**
   - Developed with JavaScript and Express.
   - Runs on port 3000.
   - Calculates the order price and applies a 10% discount.

**Communication:**

The services communicate through REST APIs using HTTP requests and JSON data.

**Project Structure:**
- `ServiceOrientedProject/order-service/`: Python service.
- `ServiceOrientedProject/pricing-service/`: JavaScript service.
- `ServiceOrientedProject/README.md`: Main project documentation.

**How to Run:**

First, start the Pricing Service:

1. Open a terminal in the `pricing-service` directory.
2. Run `npm install`.
3. Run `node app.js`.

Then, start the Order Service:

1. Open another terminal in the `order-service` directory.
2. Install dependencies using `pip install -r requirements.txt`.
3. Run `python app.py`.

**Note:** Both services must be running for the application to work correctly.