class DiscountComponent:
    """Reusable component for calculating product discounts."""

    def calculate_discount(self, price: float, percent: float) -> dict:
        if price < 0:
            raise ValueError("Price cannot be negative.")

        if not 0 <= percent <= 100:
            raise ValueError("Discount percentage must be between 0 and 100.")

        discount_amount = price * percent / 100
        final_price = price - discount_amount

        return {
            "original_price": price,
            "discount_percent": percent,
            "discount_amount": discount_amount,
            "final_price": final_price,
        }
