import pywintypes
import win32com.client

# only the registered name is used here, nothing is imported from com_server.py
calculator = win32com.client.Dispatch("TripCost.Calculator")
calculator.SetPrices(3000, 1_500_000)

total = calculator.Total(900, 3, 2)
print(f"Fuel:       {calculator.FuelCost(900):>12,.0f} toman")
print(f"Hotel:      {calculator.HotelCost(3, 2):>12,.0f} toman")
print(f"Total:      {total:>12,.0f} toman")
print(f"Per person: {calculator.PerPerson(total, 4):>12,.0f} toman")

try:
    calculator.PerPerson(total, 0)
except pywintypes.com_error as error:
    print("Error from the component:", error.excepinfo[2])
