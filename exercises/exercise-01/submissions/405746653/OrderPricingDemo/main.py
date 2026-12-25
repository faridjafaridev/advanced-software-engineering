from order_pricing import calculate_total

price = 1000
discount = 20
tax = 10

final_price = calculate_total(price, discount, tax)

print("Final Order Price:", final_price)