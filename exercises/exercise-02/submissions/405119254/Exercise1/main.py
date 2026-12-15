from discount_component import DiscountComponent


def main():
    calculator = DiscountComponent()

    try:
        price = float(input("Enter product price: "))
        percent = float(input("Enter discount percentage: "))

        result = calculator.calculate_discount(price, percent)

        print("\n--- Discount Result ---")
        print(f"Original price:  {result['original_price']:.2f}")
        print(f"Discount:        {result['discount_percent']:.2f}%")
        print(f"Discount amount: {result['discount_amount']:.2f}")
        print(f"Final price:     {result['final_price']:.2f}")

    except ValueError as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
