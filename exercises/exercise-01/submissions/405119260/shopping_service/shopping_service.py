class ShoppingService:

    def __init__(self, product_client):

        self.product_client = product_client

        self.cart = []

        self.orders = []

    def add_to_cart(self, product_id, quantity):

        product = self.product_client.get_product(product_id)

        cart_item = {
            "product_id": product["id"],
            "name": product["name"],
            "price": product["price"],
            "quantity": quantity
        }

        self.cart.append(cart_item)

        return self.cart

    def get_cart(self):

        return self.cart

    def calculate_total(self):

        total = 0

        for item in self.cart:

            total += item["price"] * item["quantity"]

        return total

    def create_order(self):

        if not self.cart:
            return None

        order = {
            "order_id": len(self.orders) + 1,
            "items": [item.copy() for item in self.cart],
            "total": self.calculate_total(),
            "status": "Created"
        }

        self.orders.append(order)

        self.cart.clear()

        return order

    def get_orders(self):

        return self.orders