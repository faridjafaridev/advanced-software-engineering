' VBScript client: uses the registered COM component. Run with: cscript //nologo client.vbs
Option Explicit
Dim calc

On Error Resume Next
Set calc = CreateObject("GradeBridge.Calculator")
If Err.Number <> 0 Then
    WScript.Echo "ERROR: Cannot create GradeBridge.Calculator. Run build.bat and register.bat (as Administrator)."
    WScript.Echo Err.Description
    WScript.Quit 1
End If
On Error GoTo 0

calc.AddCourse "Math", 3, 18
calc.AddCourse "Physics", 3, 14
calc.AddCourse "Lab", 1, 20
WScript.Echo "Average: " & Replace(FormatNumber(calc.GetAverage(), 2), ",", ".")
WScript.Echo "Status: " & calc.GetStatus()
