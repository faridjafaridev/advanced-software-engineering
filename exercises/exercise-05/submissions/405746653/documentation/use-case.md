# Use Case Description

## 1. Introduction

This document describes the interactions between the users and the Online Shopping System.

## 2. Actors

### Customer
The customer can:
- View all products.
- View product details.
- Check product availability.
- Create an order.
- Make a simulated payment through the ordering process.
- Track an order by its ID.

### Admin
The administrator can:
- Add new products.
- Edit existing product information.
- View all orders.
- View order details.

These operations are performed through the available REST APIs. A separate login and role-based access control system is not implemented.

## 3. Use Case Descriptions

| Use Case | Actor | Description |
|---|---|---|
| View Products | Customer | Retrieves the list of products. |
| View Product Details | Customer | Retrieves information about a specific product. |
| Check Stock | Customer | Checks product availability. |
| Create Order | Customer | Submits an order request. |
| Make Payment | Customer | Payment is simulated during order processing. |
| Track Order | Customer | Retrieves order information using its ID. |
| Add Product | Admin | Adds a new product. |
| Edit Product | Admin | Updates product information. |
| Manage Orders | Admin | Retrieves order records. |

## 4. Use Case Diagram

```mermaid
flowchart LR
    Customer([Customer])
    Admin([Admin])

    subgraph System["Online Shopping System"]
        UC1((View Products))
        UC2((View Product Details))
        UC3((Check Stock))
        UC4((Create Order))
        UC5((Make Simulated Payment))
        UC6((Track Order))
        UC7((Add Product))
        UC8((Edit Product))
        UC9((View Orders))
    end

    Customer --- UC1
    Customer --- UC2
    Customer --- UC3
    Customer --- UC4
    Customer --- UC5
    Customer --- UC6

    Admin --- UC1
    Admin --- UC7
    Admin --- UC8
    Admin --- UC9
```

## 5. Notes

- The diagram is a simplified visual representation of user interactions.
- The system does not currently implement user authentication.
- Payment is simulated and does not involve a real payment gateway.