' File: client.vbs  -- run with: cscript client.vbs
Dim cart, disc
Set cart = CreateObject("ShoppingCartCom.Cart")

cart.AddItem "Book", 100000, 2
cart.AddItem "Pen", 5000, 4
WScript.Echo "Total (no discount): " & cart.GetTotal()      ' 220000

Set disc = CreateObject("ShoppingCartCom.PercentDiscount")
disc.Percent = 10
cart.SetDiscount disc
WScript.Echo "Total (10% discount): " & cart.GetTotal()     ' 198000
