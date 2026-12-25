# Software Requirements Specification (SRS)

## 1. Introduction

### 1.1 Purpose

The purpose of this project is to design and implement an online shopping system based on Service-Oriented Architecture (SOA).

### 1.2 Project Scope

The system provides basic online shopping operations through three independent services:

- Product Service
- Order Service
- Payment Service

The services communicate through REST APIs using HTTP and JSON.

### 1.3 Intended Users

- **Customer:** Views products and creates orders.
- **Admin:** Manages product information and can retrieve order records through the available APIs.

## 2. Functional Requirements

| ID | Requirement |
|---|---|
| FR-01 | The system shall display all available products. |
| FR-02 | The system shall display details of a selected product. |
| FR-03 | The system shall allow adding new products. |
| FR-04 | The system shall allow updating product information. |
| FR-05 | The system shall check product stock before creating an order. |
| FR-06 | The system shall calculate the total order price. |
| FR-07 | The system shall create and store payment records using simulated payments. |
| FR-08 | The system shall store orders and allow users to retrieve order information. |
| FR-09 | The system shall update product stock after successful payment. |

## 3. Non-Functional Requirements

### 3.1 Modularity
Each service shall have a separate responsibility.

### 3.2 Maintainability
Each service shall be independently maintainable.

### 3.3 Reliability
The system shall handle invalid input and unavailable services using appropriate error responses.

### 3.4 Data Independence
Each service shall manage its own SQLite database.

### 3.5 Communication
Services shall exchange data through REST APIs using HTTP and JSON.

## 4. System Requirements

### 4.1 Software Requirements

- Python
- Node.js
- Flask
- Express.js
- SQLite
- Visual Studio Code
- Postman or another HTTP client for API testing

### 4.2 Hardware Requirements

A standard computer capable of running Python and Node.js is sufficient.

## 5. System Constraints

- The system currently supports one product per order.
- Payments are simulated.
- User authentication is not implemented.
- No graphical web interface is included.
- Each service uses an independent database.

## 6. Assumptions

- All three services are running when an order is submitted.
- The Product Service provides valid product information.
- The Payment Service records successful simulated payments.
- The customer provides a valid product ID and quantity.

## 7. Conclusion

This project demonstrates a basic service-oriented online shopping system with independent services, REST API communication, and separate databases.