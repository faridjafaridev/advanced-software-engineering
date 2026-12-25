# Database Design

## 1. Introduction

The system uses three independent SQLite databases. Each service manages its own data.

## 2. Product Database

Database name: `products.db`

Table: `products`

| Field | Data Type | Description |
|---|---|---|
| id | INTEGER | Primary Key |
| name | TEXT | Product name |
| price | REAL | Product price |
| stock | INTEGER | Available quantity |

## 3. Order Database

Database name: `orders.db`

Table: `orders`

| Field | Data Type | Description |
|---|---|---|
| id | INTEGER | Primary Key |
| product_id | INTEGER | Product identifier |
| product_name | TEXT | Product name |
| quantity | INTEGER | Ordered quantity |
| total_price | REAL | Total order price |
| status | TEXT | Order status |
| payment_id | INTEGER | Related payment identifier |

## 4. Payment Database

Database name: `payments.db`

Table: `payments`

| Field | Data Type | Description |
|---|---|---|
| id | INTEGER | Primary Key |
| order_id | INTEGER | Related order identifier |
| amount | REAL | Payment amount |
| status | TEXT | Payment status |

## 5. Logical Relationships

- One product can be associated with multiple orders.
- Each order in the current implementation contains one product.
- An order can have one associated payment.

These are logical relationships between independently managed services. They are not physical foreign key constraints across the databases.

## 6. Database Independence

Each service owns and manages its own database:

- Product Service manages `products.db`.
- Order Service manages `orders.db`.
- Payment Service manages `payments.db`.

Services exchange the necessary information through REST APIs instead of directly accessing each other's databases.