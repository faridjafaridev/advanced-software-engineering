نام و نام خانوادگی: یلدا شعبانی

شماره‌ی دانشجویی: 405118888

زبان برنامه‌نویسی و نسخه: Python 3.13

روش اجرای برنامه: در بخش Run توضیح داده شده است.

# Trip cost component

A software component that works out the cost of a car trip. It has no screen of its own. Other programs import it and use its interface.

**Provides** (`TripCostCalculator`): `fuel_cost`, `hotel_cost`, `total`, `per_person`

**Requires** (`PriceSource`): any object with a `price(item)` method, for the items `fuel_litre` and `hotel_night`

Two price sources are included: `FixedPrices` and `FilePrices`. A program can also write its own, and the component doesn't change.

```python
from trip_cost import FixedPrices, TripCostCalculator

calculator = TripCostCalculator(FixedPrices(fuel_litre=3000, hotel_night=1_500_000))
calculator.total(km=900, nights=3, rooms=2)   # 9216000
```

Prices are examples, in toman.

## Run

Nothing to install.

```bash
python main.py
```

Tests: `python test_trip_cost.py`

## Files

- `trip_cost/`: the component
- `main.py`: a program that uses it with two different price sources
- `prices.json`: prices for `FilePrices`
