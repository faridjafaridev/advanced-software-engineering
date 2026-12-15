# Exercise 1 - Software Component

## Goal
Create a reusable software component in Python. `DiscountComponent` has one clear responsibility: calculate a discount and return the original price, discount amount, and final price.

## Files
- `discount_component.py`: the reusable component.
- `main.py`: a small client program that uses the component.

## Run
Open a terminal in this folder and run:

```bash
python main.py
```

Example:
- Product price: `100000`
- Discount percentage: `15`

Expected final price: `85000`.

## Why this is a component
The calculation logic is encapsulated in a separate class and can be imported and reused by other Python programs without copying its implementation.
