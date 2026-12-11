from abc import ABC, abstractmethod


class ProductInterface(ABC):

    @abstractmethod
    def get_product(self, product_id):
        pass

    @abstractmethod
    def get_all_products(self):
        pass