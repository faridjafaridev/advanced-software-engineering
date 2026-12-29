from .prices import PriceSource


class TripCostCalculator:
    """Works out the cost of a car trip. All amounts are in toman."""

    def __init__(self, prices: PriceSource):
        self._prices = prices

    def fuel_cost(self, km, litres_per_100km=8):
        _check(km=km, litres_per_100km=litres_per_100km)
        litres = km * litres_per_100km / 100
        return round(litres * self._prices.price("fuel_litre"))

    def hotel_cost(self, nights, rooms=1):
        _check(nights=nights, rooms=rooms)
        return round(nights * rooms * self._prices.price("hotel_night"))

    def total(self, km, nights, rooms=1, litres_per_100km=8):
        return self.fuel_cost(km, litres_per_100km) + self.hotel_cost(nights, rooms)

    def per_person(self, total, people):
        if people < 1:
            raise ValueError("people must be at least 1")
        return round(total / people)


def _check(**values):
    for name, value in values.items():
        if value < 0:
            raise ValueError(f"{name} cannot be negative")
