import requests

from interfaces.product_interface import ProductInterface


class ProductClient(ProductInterface):

    BASE_URL = "http://localhost:8001"

    def get_product(self, product_id):

        response = requests.get(
            f"{self.BASE_URL}/products/{product_id}",
            timeout=5
        )

        response.raise_for_status()

        return response.json()

    def get_all_products(self):

        response = requests.get(
            f"{self.BASE_URL}/products",
            timeout=5
        )

        response.raise_for_status()

        return response.json()