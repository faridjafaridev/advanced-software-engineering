@echo off
REM Run from "Developer Command Prompt for VS" AS ADMINISTRATOR.
REM Use the Framework64 tools if PHP/clients are 64-bit.

REM 1) Create a strong-name key (once)
if not exist ShoppingCart.snk sn -k ShoppingCart.snk

REM 2) Compile the component into a COM-visible DLL
csc /target:library /out:ShoppingCartCom.dll /keyfile:ShoppingCart.snk /r:System.EnterpriseServices.dll AssemblyInfo.cs CartCom.cs CartServiced.cs

REM 3) Plain COM registration (also needed for DCOM)
%windir%\Microsoft.NET\Framework64\v4.0.30319\regasm.exe ShoppingCartCom.dll /codebase /tlb:ShoppingCartCom.tlb

REM 4) COM+ registration (creates the ShoppingCartApp application in Component Services)
%windir%\Microsoft.NET\Framework64\v4.0.30319\regsvcs.exe ShoppingCartCom.dll

echo Done.
