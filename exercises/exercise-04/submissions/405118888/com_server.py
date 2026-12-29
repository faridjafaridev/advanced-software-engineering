import pythoncom
import win32com.server.register
from win32com.server.exception import COMException

from trip_cost import FixedPrices, TripCostCalculator

E_INVALIDARG = -2147024809


class TripCostCom:
    """COM wrapper around the TripCostCalculator from exercise 3."""

    _reg_clsid_ = "{86A6B592-F7DF-4CB8-9BFF-C05FFC4D84B9}"
    _reg_progid_ = "TripCost.Calculator"
    _reg_desc_ = "Trip cost calculator"
    # runs in its own process, so clients don't need Python inside them
    _reg_clsctx_ = pythoncom.CLSCTX_LOCAL_SERVER
    _public_methods_ = ["SetPrices", "FuelCost", "HotelCost", "Total", "PerPerson"]

    def __init__(self):
        self.SetPrices(3000, 1_500_000)

    def SetPrices(self, fuel_litre, hotel_night):
        self._calculator = TripCostCalculator(FixedPrices(fuel_litre, hotel_night))

    def FuelCost(self, km):
        return self._run(self._calculator.fuel_cost, km)

    def HotelCost(self, nights, rooms):
        return self._run(self._calculator.hotel_cost, nights, rooms)

    def Total(self, km, nights, rooms):
        return self._run(self._calculator.total, km, nights, rooms)

    def PerPerson(self, total, people):
        return self._run(self._calculator.per_person, total, people)

    def _run(self, method, *args):
        try:
            # a double can hold bigger amounts than COM's 32-bit integer
            return float(method(*args))
        except ValueError as error:
            raise COMException(str(error), scode=E_INVALIDARG)


if __name__ == "__main__":
    win32com.server.register.UseCommandLine(TripCostCom)
