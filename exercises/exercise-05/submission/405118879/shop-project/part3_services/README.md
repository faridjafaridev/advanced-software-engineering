# Part 3 – Service-Oriented Architecture (SOA)

## Overview
This project implements a simple Service-Oriented Architecture (SOA) system consisting of two independent services developed using different programming languages: Python and Java.

The system simulates a basic ordering process in which the Order Service communicates with the Product Service through HTTP requests.

## Architecture

The system consists of two independent services:

### 1. Product Service (Python)
- Runs on port `8001`.
- Uses the Inventory Component developed in Part 1.
- Provides product information.
- Supports stock reservation.
- Exposes REST-like HTTP endpoints.

### 2. Order Service (Java)
- Runs on port `8002`.
- Handles customer orders.
- Communicates with the Product Service through HTTP.
- Calculates the total order price.
- Stores registered orders in memory.

## Communication Flow

1. The client sends an order request to the Order Service.
2. The Order Service sends an HTTP request to the Product Service to reserve the requested quantity.
3. The Product Service checks product availability and updates the stock.
4. If the reservation is successful, the Order Service calculates the total price and creates the order.
5. The result is returned to the client as a JSON response.

## Project Structure

```text
part3_soa/
│
├── product_service/
│   └── product_service.py
│
├── order_service/
│   ├── OrderService.java
│   └── run.bat
│
├── test_client.py
└── README.md
```

## How to Run

Make sure Python and Java JDK are installed.

**Step 1 – Start Product Service**

```bash
python product_service/product_service.py
```

**Step 2 – Start Order Service**

Run the `run.bat` file inside the `order_service` directory.

**Step 3 – Run Tests**

```bash
python test_client.py
```

## Test Scenarios

The test client checks the following scenarios:

- Retrieving the list of products.
- Creating a valid order.
- Handling insufficient stock.
- Handling requests for non-existent products.
- Retrieving the list of registered orders.
- Checking updated product stock.

## Technologies Used

- Python
- Java
- HTTP
- JSON
- REST-style APIs

## Key Concepts

- Service-Oriented Architecture (SOA)
- Independent Services
- Inter-Service Communication
- HTTP-based Communication
- Service Reusability
- Separation of Concerns

**Advanced Software Engineering – Assignment 3**