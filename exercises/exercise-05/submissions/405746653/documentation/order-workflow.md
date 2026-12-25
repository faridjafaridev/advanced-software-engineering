# Order Processing Workflow

## 1. Introduction

This document describes the steps involved in creating and processing an order in the Online Shopping System.

## 2. Workflow Steps

1. The customer sends a request to create an order.
2. The Order Service validates the request data.
3. The Order Service requests product information from the Product Service.
4. The Product Service returns the product details and available stock.
5. The Order Service checks whether enough stock is available.
6. If stock is insufficient, the order request is rejected.
7. If stock is available, the Order Service calculates the total price.
8. The Order Service sends a payment request to the Payment Service.
9. The Payment Service records the simulated payment and returns its result.
10. If payment is successful, the Order Service requests a stock reduction from the Product Service.
11. The Order Service saves the order with the status `Confirmed`.
12. The Order Service returns the order information to the customer.

## 3. Workflow Diagram

```mermaid id="5h1v4m"
flowchart TD
    A([Start]) --> B[Customer sends order request]
    B --> C[Validate request]
    C --> D[Get product information]
    D --> E{Product exists?}
    E -->|No| F[Return Product Not Found]
    E -->|Yes| G{Stock available?}
    G -->|No| H[Reject order]
    G -->|Yes| I[Calculate total price]
    I --> J[Send payment request]
    J --> K[Payment Service records payment]
    K --> L{Payment successful?}
    L -->|No| M[Return payment error]
    L -->|Yes| N[Update product stock]
    N --> O[Save confirmed order]
    O --> P[Return order confirmation]
    F --> Z([End])
    H --> Z
    M --> Z
    P --> Z
```

## 4. Important Notes

- An order contains one product in the current implementation.
- The total price is calculated by multiplying the product price by the requested quantity.
- Payment is simulated; no real financial transaction takes place.
- Product stock is reduced only after successful payment.
- If a service is unavailable, the Order Service returns an error response.

## 5. Order Status

The current successful order status is `Confirmed`.