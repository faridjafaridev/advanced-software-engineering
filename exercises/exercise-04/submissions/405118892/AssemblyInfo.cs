// File: AssemblyInfo.cs
using System.EnterpriseServices;
using System.Reflection;
using System.Runtime.InteropServices;

[assembly: AssemblyTitle("ShoppingCartCom")]
[assembly: AssemblyVersion("1.0.0.0")]
[assembly: ComVisible(false)]
[assembly: Guid("B9747415-E735-477C-9990-92C4FC28025F")]   // type library id

// COM+ settings
[assembly: ApplicationName("ShoppingCartApp")]
[assembly: ApplicationActivation(ActivationOption.Server)]  // run in its own process (dllhost.exe)
