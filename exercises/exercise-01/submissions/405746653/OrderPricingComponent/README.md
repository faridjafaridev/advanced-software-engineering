# Order Pricing Component

## 1. Overview
Order Pricing Component is a reusable software component developed in Python. It calculates the final price of an order based on the original price, discount percentage, and tax percentage.

## 2. Features
- Calculates discount.
- Calculates tax after discount.
- Validates input values.
- Raises exceptions for invalid inputs.

## 3. Public Interface

### Function: `calculate_total(price, discount_percent, tax_percent)`

**Inputs:**
- `price`: Original order price. Must be non-negative.
- `discount_percent`: Discount percentage (0–100).
- `tax_percent`: Tax percentage (0–100).

**Output:**
- Returns the final order price as a number.

**Exceptions:**
- `ValueError`: Raised when an input value is invalid.

## 4. Usage Example

```python
from order_pricing import calculate_total

result = calculate_total(1000, 20, 10)
print(result)  # 880.0
```

## 5. Testing
Unit tests are implemented using Python's `unittest` framework.

Run tests with:

```bash
python -m unittest discover -s tests -v
```

## 6. Technology
- Programming Language: Python
- Testing Framework: unittest