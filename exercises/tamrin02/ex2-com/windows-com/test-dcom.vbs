' DCOM client: creates the object on a remote machine.
' Edit SERVER_NAME, make sure the class is registered on the server (register.bat),
' DCOM permissions are set (dcomcnfg) and the firewall allows RPC (TCP 135 + dynamic ports).
Option Explicit
Const SERVER_NAME = "SERVER01"
Dim calc

' The second argument is the machine name: the object runs on the server, we only hold a proxy.
Set calc = CreateObject("Sae.InvoiceCalculator", SERVER_NAME)
calc.AddItem "Remote item", 1000, 3
WScript.Echo "Total computed on " & SERVER_NAME & " = " & calc.GetTotal()
Set calc = Nothing
