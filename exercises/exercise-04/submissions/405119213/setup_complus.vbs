' File: setup_complus.vbs  - Run as Administrator:  cscript setup_complus.vbs
' Creates a COM+ server application and adds the Bank.Account component to it.

Const APP_NAME = "BankApp"

Set catalog = CreateObject("COMAdmin.COMAdminCatalog")

' 1) Create a new COM+ application
Set apps = catalog.GetCollection("Applications")
apps.Populate
Set app = apps.Add
app.Value("Name") = APP_NAME
app.Value("Description") = "COM+ application hosting Bank.Account"
app.Value("Activation") = 1            ' 0 = Library (in-process), 1 = Server (dllhost.exe)
apps.SaveChanges
WScript.Echo "Application created: " & APP_NAME

' 2) Import the already-registered component into the application
catalog.ImportComponent APP_NAME, "Bank.Account"
WScript.Echo "Component imported: Bank.Account"

' 3) Configure COM+ services for the component
apps.Populate
For i = 0 To apps.Count - 1
  If apps.Item(i).Value("Name") = APP_NAME Then
    appKey = apps.Item(i).Key
  End If
Next

Set comps = apps.GetCollection("Components", appKey)
comps.Populate
For i = 0 To comps.Count - 1
  comps.Item(i).Value("Transaction") = 2           ' 2 = Supported
  comps.Item(i).Value("JustInTimeActivation") = True
Next
comps.SaveChanges
WScript.Echo "Transaction = Supported, JIT activation = enabled"

' 4) (Optional) export an application proxy (.msi) to install on DCOM clients
catalog.ExportApplication APP_NAME, "C:\BankAppProxy.msi", 6
WScript.Echo "Proxy exported: C:\BankAppProxy.msi"
