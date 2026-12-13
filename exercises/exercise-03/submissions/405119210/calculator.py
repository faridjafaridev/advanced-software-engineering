def calculate_discount(price, discount_percent):
    if price < 0 or discount_percent < 0 or discount_percent > 100:
        raise ValueError('مقدار قیمت یا درصد تخفیف معتبر نیست.')
    return round(price * discount_percent / 100)


def calculate_tax(amount, tax_percent):
    if amount < 0 or tax_percent < 0:
        raise ValueError('مقدار مبلغ یا مالیات معتبر نیست.')
    return round(amount * tax_percent / 100)


def final_invoice(price, discount_percent=0, tax_percent=9):
    discount = calculate_discount(price, discount_percent)
    after_discount = price - discount
    tax = calculate_tax(after_discount, tax_percent)
    total = after_discount + tax
    return {
        'price': price,
        'discount': discount,
        'tax': tax,
        'total': total,
    }
