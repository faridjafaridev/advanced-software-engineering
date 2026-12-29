Dim calculator, total
Set calculator = CreateObject("TripCost.Calculator")
calculator.SetPrices 3000, 1500000

total = calculator.Total(900, 3, 2)
WScript.Echo "Total from VBScript: " & total & " toman"
WScript.Echo "Per person: " & calculator.PerPerson(total, 4) & " toman"
