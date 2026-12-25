# API Documentation

## 1. Introduction

The system uses REST APIs to enable communication between its independent services.

All requests and responses use JSON format.

## 2. Product Service

Base URL: `http://localhost:3000`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/products` | Retrieve all products |
| GET | `/products/{id}` | Retrieve a specific product |
| POST | `/products` | Add a new product |
| PUT | `/products/{id}` | Update product information |
| PATCH | `/products/{id}/stock` | Reduce product stock |

### Add Product Example

Request:

```json
{
  "name": "Keyboard",
  "price": 300,
  "stock": 15
}
```

## 3. Order Service

Base URL: `http://localhost:5000`

| Method | Endpoint | Description |
|---|---|---|
| POST | `/orders` | Create a new order |
| GET | `/orders` | Retrieve all orders |
| GET | `/orders/{id}` | Retrieve a specific order |

### Create Order Example

Request:

```json
{
  "product_id": 1,
  "quantity": 2
}
```

The Order Service retrieves product information, checks stock availability, calculates the total price, and communicates with the Payment Service.

## 4. Payment Service

Base URL: `http://localhost:5001`

| Method | Endpoint | Description |
|---|---|---|
| POST | `/payments` | Create a payment record |
| GET | `/payments` | Retrieve all payments |
| GET | `/payments/{id}` | Retrieve a specific payment |

### Create Payment Example

Request:

```json
{
  "order_id": 1,
  "amount": 2000
}
```

The payment is simulated and does not connect to a real banking or payment gateway.

## 5. HTTP Status Codes

| Status Code | Meaning |
|---|---|
| 200 | Request successful |
| 201 | Resource created successfully |
| 400 | Invalid request or insufficient stock |
| 404 | Resource not found |
| 503 | Another required service is unavailable |

## 6. Service Communication

The Order Service communicates with:

- Product Service to retrieve product information and update stock.
- Payment Service to create payment records.

The services exchange data using HTTP requests and JSON responses.