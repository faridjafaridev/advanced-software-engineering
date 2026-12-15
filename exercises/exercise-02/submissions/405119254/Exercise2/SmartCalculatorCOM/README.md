
# Smart Calculator COM Component

## Overview

This project demonstrates the development and usage of a COM component using .NET 8 and C#.

The component provides four basic mathematical operations:
- Addition
- Subtraction
- Multiplication
- Division

The component is exposed through a COM interface and accessed by a separate console application.

## Project Structure

```text
SmartCalculatorCOM/
├── CalculatorComponent/
│   ├── Interfaces/
│   │   └── ICalculator.cs
│   ├── Services/
│   │   └── Calculator.cs
│   └── CalculatorComponent.csproj
├── CalculatorClient/
│   ├── Program.cs
│   └── CalculatorClient.csproj
└── README.md
```

## Technologies

- C#
- .NET 8
- COM Interop
- Windows

## Build the Component

```powershell
dotnet build CalculatorComponent/CalculatorComponent.csproj -c Release
```

## Register the COM Component

Run PowerShell as Administrator:

```powershell
regsvr32.exe "CalculatorComponent/bin/Release/net8.0-windows/CalculatorComponent.comhost.dll"
```

## Run the Client

```powershell
dotnet run --project CalculatorClient/CalculatorClient.csproj
```

## Error Handling

The calculator prevents division by zero by throwing a `DivideByZeroException`.

## Testing

The component was tested successfully for:
- Addition
- Subtraction
- Multiplication
- Division
- Division by zero
