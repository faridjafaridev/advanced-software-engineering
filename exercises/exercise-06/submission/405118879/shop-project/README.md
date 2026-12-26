# Online Shopping Management System
### Advanced Software Engineering – Exercise 06

## 1. Project Overview

This project implements an Online Shopping Management System using software components and a Service-Oriented Architecture (SOA).

The system consists of three independent services that communicate through HTTP and exchange data in JSON format:

- **Product Service:** Manages products and inventory reservations.
- **Order Service:** Handles customer orders and coordinates the purchasing process.
- **Payment Service:** Processes simulated payments and maintains payment records.

The project also includes previously developed software components: an Inventory Component implemented in Python and a Price Calculator COM Component.

The main objective is to demonstrate software reuse, component-based development, service independence, and communication between distributed services.

## 2. Project Architecture

The system follows a Service-Oriented Architecture.

The Order Service acts as the coordinator of the purchasing process and communicates with the Product Service and Payment Service.

### Services

| Service | Language | Port | Responsibility |
|---|---|---:|---|
| Product Service | Python | 8001 | Product management and inventory |
| Order Service | Java | 8002 | Order management and service coordination |
| Payment Service | Python | 8003 | Payment processing |

### Purchase Workflow

1. The client sends an order request to the Order Service.
2. The Order Service requests a product reservation from the Product Service.
3. If the reservation succeeds, the Order Service sends a payment request to the Payment Service.
4. If payment succeeds, the Order Service confirms the reservation using the `commit` operation.
5. If payment fails, the Order Service releases the reserved inventory using the `release` operation.
6. The Order Service records the final order status.

### Order Statuses

- `paid`: Payment and inventory confirmation succeeded.
- `payment_failed`: Payment failed and the inventory reservation was released.
- `payment_success_commit_failed`: Payment succeeded, but inventory confirmation failed.

## 3. Project Structure

```text
shop-project/
│
├── README.md
│
├── part1_component/
│   ├── inventory/
│   │   ├── __init__.py
│   │   └── component.py
│   └── demo.py
│
├── part2_com/
│   ├── client.ps1
│   ├── client.py
│   └── price_com.py
│
└── part3_services/
    ├── product_service/
    │   └── product_service.py
    │
    ├── order_service/
    │   ├── OrderService.java
    │   └── run.bat
    │
    ├── payment_service/
    │   └── payment_service.py
    │
    └── test_client.py
```

## 4. Technologies Used

- Python
- Java
- HTTP and REST-style APIs
- JSON
- Python `http.server`
- Java `HttpServer` and `HttpClient`
- Windows COM Automation
- pywin32
- Git and GitHub

## 5. Software Components

### 5.1 Inventory Component

The Inventory Component is implemented in Python and provides product and inventory management functionality.

Main operations:

- `add_product`: Adds a new product.
- `find_by_id`: Finds a product by its ID.
- `get_all`: Returns all products.
- `reserve`: Reserves available product stock using a unique reservation ID.
- `release`: Releases an existing reservation and restores the stock.
- `commit`: Confirms a reservation after successful payment.

The Product Service reuses this component instead of implementing inventory management independently.

### 5.2 COM Price Calculator

The COM Component provides price calculation functionality and can be accessed by different client applications.

Available methods:

- `Subtotal`: Calculates the subtotal based on price and quantity.
- `Discount`: Calculates the discount amount.
- `Total`: Calculates the final price after discount and tax.

The component is implemented in Python using pywin32 and includes Python and PowerShell clients.

## 6. API Documentation

### 6.1 Product Service

Base URL:

`http://127.0.0.1:8001`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/products` | Retrieves all products |
| GET | `/products/{id}` | Retrieves a product by ID |
| POST | `/products/{id}/reserve` | Reserves product stock |
| POST | `/products/reservations/{id}/release` | Releases a reservation |
| POST | `/products/reservations/{id}/commit` | Confirms a reservation |

Example reservation request:

```http
POST /products/1/reserve?quantity=2&reservation_id=ORD-0001
```

### 6.2 Order Service

Base URL:

`http://127.0.0.1:8002`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/orders` | Retrieves all orders |
| POST | `/orders?product_id={id}&quantity={n}` | Creates an order |

Example:

```http
POST /orders?product_id=1&quantity=2
```

To simulate a failed payment:

```http
POST /orders?product_id=1&quantity=2&simulate_failure=true
```

### 6.3 Payment Service

Base URL:

`http://127.0.0.1:8003`

| Method | Endpoint | Description |
|---|---|---|
| POST | `/payments` | Creates a payment |
| GET | `/payments` | Retrieves all payments |
| GET | `/payments/{id}` | Retrieves a payment by ID |
| GET | `/payments/order/{id}` | Retrieves payments associated with an order |

Example payment request:

```http
POST /payments
Content-Type: application/json

{
    "order_id": "ORD-0001",
    "amount": 90000000,
    "payment_method": "simulation",
    "simulate_failure": false
}
```

The Payment Service returns a `success` field to indicate whether the simulated payment succeeded.

## 7. Installation and Execution

### Prerequisites

- Python 3
- Java Development Kit (JDK 11 or later)
- pywin32 (required for the COM Component)
- Windows operating system for COM execution

### Step 1: Start the Product Service

Open a terminal:

```bash
cd part3_services/product_service
python product_service.py
```

The service runs on port `8001`.

### Step 2: Start the Order Service

Open another terminal:

```bash
cd part3_services/order_service
run.bat
```

The Java service runs on port `8002`.

### Step 3: Start the Payment Service

Open another terminal:

```bash
cd part3_services/payment_service
python payment_service.py
```

The service runs on port `8003`.

### Step 4: Run the Test Client

Open another terminal:

```bash
cd part3_services
python test_client.py
```

The test client sends requests to the services and displays their responses.

**Note:** All three services must be running before executing the integration tests.

## 8. Testing Scenarios

The test client covers the following scenarios:

1. Retrieving the product list.
2. Creating an order with successful payment.
3. Creating an order with simulated payment failure.
4. Rejecting an order when stock is insufficient.
5. Checking the updated product inventory.
6. Retrieving all registered orders.
7. Retrieving all payment records.

Expected behavior:

- Successful payment results in a `paid` order.
- Failed payment results in a `payment_failed` order and releases the reserved stock.
- Insufficient inventory prevents order creation.

## 9. Design Considerations and Limitations

- Each service runs independently and exposes its own HTTP endpoints.
- Services communicate using HTTP and JSON.
- The Inventory Component is reused by the Product Service.
- Unique reservation IDs associate inventory reservations with individual orders.
- Locks are used to protect shared in-memory data from concurrent access.

Current limitations:

- Orders, payments, products, and reservations are stored in memory.
- Data is lost when the corresponding service restarts.
- Payment processing is simulated and does not connect to a real payment gateway.
- The system does not currently implement authentication or authorization.
- Distributed failure recovery and persistent transaction management require further development.

## 10. Conclusion

This project demonstrates how reusable software components and independent services can be combined to build a medium-sized software system.

By separating product, order, and payment responsibilities, the system demonstrates service independence, inter-service communication, component reuse, and coordination of a multi-step business process.

**Course:** Advanced Software Engineering  
**Exercise:** 06