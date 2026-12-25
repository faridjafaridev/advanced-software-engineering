# Online Shopping System Based on Service-Oriented Architecture (SOA)

## 1. Project Overview

This project is a simple online shopping system developed using Service-Oriented Architecture (SOA).

The system consists of three independent services that communicate with each other through REST APIs using HTTP and JSON.

## 2. System Architecture

The project contains three services:

### Product Service
- Programming Language: JavaScript
- Framework: Node.js and Express
- Port: 3000
- Database: SQLite (`products.db`)
- Responsibilities:
  - Display products
  - Add new products
  - Update product information
  - Manage product stock

### Order Service
- Programming Language: Python
- Framework: Flask
- Port: 5000
- Database: SQLite (`orders.db`)
- Responsibilities:
  - Create orders
  - Retrieve order information
  - Calculate order totals
  - Communicate with Product and Payment Services

### Payment Service
- Programming Language: Python
- Framework: Flask
- Port: 5001
- Database: SQLite (`payments.db`)
- Responsibilities:
  - Process simulated payments
  - Store payment information
  - Retrieve payment records

## 3. Technologies Used

- Python
- JavaScript
- Node.js
- Express.js
- Flask
- SQLite
- REST API
- JSON
- HTTP

## 4. Project Structure

```text
OnlineShoppingSOA/
│
├── documentation/
│   ├── SRS.md
│   ├── use-case.md
│   ├── architecture.md
│   ├── api-documentation.md
│   ├── database-design.md
│   └── order-workflow.md
│
├── product-service/
│   ├── app.js
│   ├── database.js
│   └── products.db
│
├── order-service/
│   ├── app.py
│   ├── database.py
│   └── orders.db
│
├── payment-service/
│   ├── app.py
│   ├── database.py
│   └── payments.db
│
└── README.md
```

## 5. Installation and Execution

### Step 1: Product Service

Open a terminal in the `product-service` directory.

Install dependencies:

```bash
npm install
```

Start the service:

```bash
node app.js
```

The service runs on:

`http://localhost:3000`

### Step 2: Order Service

Open another terminal in the `order-service` directory.

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install flask requests
```

Start the service:

```bash
python app.py
```

The service runs on:

`http://localhost:5000`

### Step 3: Payment Service

Open another terminal in the `payment-service` directory.

Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Install Flask:

```bash
pip install flask
```

Start the service:

```bash
python app.py
```

The service runs on:

`http://localhost:5001`

All three services must be running simultaneously.

## 6. API Endpoints

### Product Service

| Method | Endpoint | Description |
|---|---|---|
| GET | /products | Get all products |
| GET | /products/{id} | Get product details |
| POST | /products | Add a product |
| PUT | /products/{id} | Update a product |
| PATCH | /products/{id}/stock | Reduce product stock |

### Order Service

| Method | Endpoint | Description |
|---|---|---|
| POST | /orders | Create an order |
| GET | /orders | Get all orders |
| GET | /orders/{id} | Get order details |

### Payment Service

| Method | Endpoint | Description |
|---|---|---|
| POST | /payments | Create a payment |
| GET | /payments | Get all payments |
| GET | /payments/{id} | Get payment details |

## 7. Order Processing Workflow

1. The customer sends an order request to the Order Service.
2. The Order Service requests product information from the Product Service.
3. The Product Service returns product details and available stock.
4. The Order Service checks stock availability and calculates the total price.
5. The Order Service sends a payment request to the Payment Service.
6. The Payment Service records a simulated payment.
7. If payment succeeds, the Order Service requests a stock update.
8. The order is stored in the Order Service database and its status becomes `Confirmed`.

## 8. Database Design

Each service owns an independent SQLite database:

- `products.db`: Stores product information and stock.
- `orders.db`: Stores order details and status.
- `payments.db`: Stores payment records.

This separation allows each service to manage its own data independently.

## 9. Testing

The following operations have been tested:

- Retrieving products
- Adding and updating products
- Updating product stock
- Creating orders
- Retrieving orders
- Creating simulated payments
- Retrieving payment records
- Validating invalid input
- Communication between all three services
- Persistence of data after restarting services

## 10. Limitations and Future Improvements

- Payments are simulated; no real payment gateway is connected.
- User authentication and authorization are not implemented.
- The system currently supports one product per order.
- Distributed transaction management and automatic payment refunds are not implemented.
- A web-based user interface can be added in future versions.

## 11. Conclusion

This project demonstrates the implementation of a service-oriented online shopping system using three independent services developed with different technologies.

The services communicate through REST APIs and JSON, while each service maintains its own SQLite database.