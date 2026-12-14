# Software Component – Inventory Management

## 📌 Course Information

- **Course:** Advanced Software Engineering (مهندسی نرم‌افزار پیشرفته)
- **Assignment:** Exercise 1 – Implementing a Software Component
- **Description:** Writing a software component using an arbitrary programming language.
- **Programming Language:** Python

---

## 🎯 Project Overview

This project implements a simple **Inventory Management Component** using Python.

The purpose of this exercise is to demonstrate how a software component can be designed as an independent, reusable unit with clearly defined interfaces and internal implementation.

The component provides basic inventory management operations, including adding products, retrieving product information, and reserving products.

## ⚙️ Component Features

The `InventoryComponent` provides the following operations:

| Method | Description |
|---|---|
| `add_product(product)` | Adds a new product to the inventory. |
| `find_by_id(product_id)` | Finds a product by its ID. |
| `get_all()` | Returns all available products. |
| `reserve(product_id, quantity)` | Reserves a specified quantity of a product. |

### Implemented Validations

- Prevents duplicate product IDs.
- Rejects negative prices and stock quantities.
- Prevents reservations exceeding available stock.
- Rejects zero or negative reservation quantities.
- Returns `None` when a product does not exist.
- Uses `Lock` to protect stock reservation operations from concurrent access.

## 📁 Project Structure

```text
part1_component/
│
├── demo.py
│
└── inventory/
    ├── __init__.py
    └── component.py
```

- **component.py:** Contains the component implementation, product model, and abstract interface.
- **__init__.py:** Exposes the component's public interface.
- **demo.py:** Demonstrates and tests the component's functionality.

## ▶️ How to Run

Make sure Python 3 is installed.

Run the following command from the `part1_component` directory:

```bash
python demo.py
```

## 🧪 Test Scenarios

The demonstration script checks the following scenarios:

1. Successfully reserving products.
2. Updating stock after a successful reservation.
3. Rejecting reservations exceeding available stock.
4. Rejecting negative reservation quantities.
5. Returning `None` for an unknown product ID.

### Expected Output

```text
[PASS] Reserve 2 laptops
[PASS] Stock is now 3
[PASS] Reject over-order
[PASS] Reject negative quantity
[PASS] Unknown product is None
```

---

## 📝 Assignment Information

**Part 1 – Software Component Implementation**

This project was developed as part of the Advanced Software Engineering course assignment.