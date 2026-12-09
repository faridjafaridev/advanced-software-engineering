' Client for the COM component (late binding through IDispatch).
' Run:  cscript //nologo test.vbs
Option Explicit
Dim calc

' CreateObject: ProgID -> CLSID (registry) -> class factory -> new object (RefCount = 1)
Set calc = CreateObject("Sae.InvoiceCalculator")

calc.SetTaxRate 10
calc.AddItem "Book", 1500000, 2
calc.AddItem "Pen", 50000, 4
WScript.Echo "Subtotal = " & calc.GetSubtotal()
WScript.Echo "Tax      = " & calc.GetTax()
WScript.Echo "Total    = " & calc.GetTotal()

' Error handling: invalid input returns an HRESULT (E_INVALIDARG) as a VBScript error
On Error Resume Next
calc.SetTaxRate 500
If Err.Number <> 0 Then WScript.Echo "Expected error: 0x" & Hex(Err.Number) & " - " & Err.Description
On Error Goto 0

' Release: setting the variable to Nothing releases the reference
Set calc = Nothing
WScript.Echo "Done."
