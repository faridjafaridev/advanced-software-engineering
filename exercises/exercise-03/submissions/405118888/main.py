from pathlib import Path

from trip_cost import FilePrices, FixedPrices, TripCostCalculator


def show(title, calculator):
    total = calculator.total(km=900, nights=3, rooms=2)
    print(title)
    print(f"  fuel:       {calculator.fuel_cost(900):>12,} toman")
    print(f"  hotel:      {calculator.hotel_cost(3, rooms=2):>12,} toman")
    print(f"  total:      {total:>12,} toman")
    print(f"  per person: {calculator.per_person(total, people=4):>12,} toman")


prices_file = Path(__file__).parent / "prices.json"
show("Prices from prices.json", TripCostCalculator(FilePrices(prices_file)))
show("Cheap season, prices set in code", TripCostCalculator(FixedPrices(3000, 900_000)))
