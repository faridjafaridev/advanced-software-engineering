import json
from typing import Protocol


class PriceSource(Protocol):
    """What the calculator requires: anything that can tell the price of an item."""

    def price(self, item: str) -> int: ...


class FixedPrices:
    def __init__(self, fuel_litre, hotel_night):
        self._prices = {"fuel_litre": fuel_litre, "hotel_night": hotel_night}

    def price(self, item):
        return self._prices[item]


class FilePrices:
    """Reads the file on every call, so a changed price is used right away."""

    def __init__(self, path):
        self._path = path

    def price(self, item):
        with open(self._path, encoding="utf-8") as file:
            return json.load(file)[item]
