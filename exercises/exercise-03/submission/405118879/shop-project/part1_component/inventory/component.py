from abc import ABC, abstractmethod
from dataclasses import dataclass
from threading import Lock


@dataclass
class Product:
    id: int
    name: str
    price: int
    stock: int


class IInventory(ABC):
    
    @abstractmethod
    def add_product(self, product): ...

    @abstractmethod
    def find_by_id(self, product_id): ...

    @abstractmethod
    def get_all(self): ...

    @abstractmethod
    def reserve(self, product_id, quantity): ...


class InventoryComponent(IInventory):

    def __init__(self):
        self._products = {}
        self._lock = Lock()

    def add_product(self, product):
        if product.price < 0 or product.stock < 0:
            raise ValueError("Price and stock must be >= 0")
        if product.id in self._products:
            raise ValueError("Duplicate product id")
        self._products[product.id] = product

    def find_by_id(self, product_id):
        return self._products.get(product_id)  

    def get_all(self):
        return list(self._products.values())

    def reserve(self, product_id, quantity):
        with self._lock:
            product = self._products.get(product_id)
            if product is None or quantity <= 0 or product.stock < quantity:
                return False
            product.stock -= quantity
            return True
