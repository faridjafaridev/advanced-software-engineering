def calculate_total(price, discount_percent, tax_percent):

    if price < 0:
        raise ValueError("Price cannot be negative")

    if not 0 <= discount_percent <= 100:
        raise ValueError("Invalid discount percentage")

    if not 0 <= tax_percent <= 100:
        raise ValueError("Invalid tax percentage")

    discount = price * discount_percent / 100

    discounted_price = price - discount

    tax = discounted_price * tax_percent / 100

    final_price = discounted_price + tax

    return final_price