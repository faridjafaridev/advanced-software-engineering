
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
    def add_product(self, product):
        ...

    @abstractmethod
    def find_by_id(self, product_id):
        ...

    @abstractmethod
    def get_all(self):
        ...

    @abstractmethod
    def reserve(self, product_id, quantity, reservation_id):
        ...

    @abstractmethod
    def release(self, reservation_id):
        ...

    @abstractmethod
    def commit(self, reservation_id):
        ...


class InventoryComponent(IInventory):

    def __init__(self):
        self._products = {}
        self._reservations = {}
        self._lock = Lock()

    def add_product(self, product):
        with self._lock:
            if product.price < 0 or product.stock < 0:
                raise ValueError("Price and stock must be >= 0")

            if product.id in self._products:
                raise ValueError("Duplicate product id")

            self._products[product.id] = product

    def find_by_id(self, product_id):
        with self._lock:
            return self._products.get(product_id)

    def get_all(self):
        with self._lock:
            return list(self._products.values())

    def reserve(self, product_id, quantity, reservation_id):
        with self._lock:
            product = self._products.get(product_id)

            if (
                product is None
                or quantity <= 0
                or not reservation_id
                or reservation_id in self._reservations
                or product.stock < quantity
            ):
                return False

            product.stock -= quantity

            self._reservations[reservation_id] = {
                "product_id": product_id,
                "quantity": quantity
            }

            return True

    def release(self, reservation_id):
        with self._lock:
            reservation = self._reservations.get(reservation_id)

            if reservation is None:
                return False

            product = self._products.get(reservation["product_id"])

            if product is None:
                return False

            product.stock += reservation["quantity"]
            del self._reservations[reservation_id]

            return True

    def commit(self, reservation_id):
        with self._lock:
            reservation = self._reservations.get(reservation_id)

            if reservation is None:
                return False

            del self._reservations[reservation_id]

            return True
