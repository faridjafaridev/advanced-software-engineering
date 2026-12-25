# System Architecture

## 1. Architecture Overview

The Online Shopping System is designed using Service-Oriented Architecture (SOA).

The system consists of three independent services. Each service is responsible for a specific business function and communicates with other services through REST APIs using HTTP and JSON.

## 2. System Components

### 2.1 Product Service
- Language: JavaScript
- Framework: Node.js and Express
- Port: 3000
- Database: SQLite
- Responsibility: Managing products, prices, and stock.

### 2.2 Order Service
- Language: Python
- Framework: Flask
- Port: 5000
- Database: SQLite
- Responsibility: Creating orders, calculating totals, and coordinating other services.

### 2.3 Payment Service
- Language: Python
- Framework: Flask
- Port: 5001
- Database: SQLite
- Responsibility: Simulating payments and storing payment records.

## 3. Service Communication

The Order Service acts as the coordinator of the ordering process.

1. The customer sends an order request to the Order Service.
2. The Order Service requests product information from the Product Service.
3. The Product Service returns product details and stock information.
4. The Order Service sends a payment request to the Payment Service.
5. The Payment Service returns the payment result.
6. After successful payment, the Order Service requests a stock update from the Product Service.
7. The Order Service stores the order and returns the result to the customer.

## 4. Architecture Diagram

```mermaid
flowchart TD
    User[Customer / Admin]
    Order[Order Service<br/>Python Flask<br/>Port 5000]
    Product[Product Service<br/>Node.js Express<br/>Port 3000]
    Payment[Payment Service<br/>Python Flask<br/>Port 5001]

    User -->|HTTP / JSON| Order
    Order -->|GET Product| Product
    Product -->|Product Details| Order
    Order -->|POST Payment| Payment
    Payment -->|Payment Result| Order
    Order -->|PATCH Stock| Product
    Order -->|Order Response| User
```

## 5. Design Principles

- **Service Independence:** Each service has its own responsibilities and database.
- **Loose Coupling:** Services communicate through APIs instead of directly accessing each other's code or databases.
- **Separation of Concerns:** Product, order, and payment operations are handled by separate services.
- **Reusability:** Each service exposes APIs that can be used by other system components.

## 6. Limitations

This project is an educational SOA implementation. It does not include production-level distributed transaction management, authentication, or a real payment gateway.