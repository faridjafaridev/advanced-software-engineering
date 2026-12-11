class ProductService:

    def __init__(self):

        self.products = [
            {
                "id": 1,
                "name": "PC",
                "price": 2000
            },
            {
                "id": 2,
                "name": "keyboard",
                "price": 150
            },
            {
                "id": 3,
                "name": "mouse",
                "price": 90
            },
            {
                "id": 4,
                "name": "light",
                "price": 45
            },
            {
                "id": 5,
                "name": "monitor",
                "price": 500
            },
            {
                "id": 6,
                "name": "webcam",
                "price": 300
            }
        ]

    def get_all_products(self):

        return self.products

    def get_product(self, product_id):

        for product in self.products:

            if product["id"] == product_id:
                return product

        return None

    def add_product(self, name, price):

        new_id = max(
            (product["id"] for product in self.products),
            default=0
        ) + 1

        product = {
            "id": new_id,
            "name": name,
            "price": price
        }

        self.products.append(product)

        return product