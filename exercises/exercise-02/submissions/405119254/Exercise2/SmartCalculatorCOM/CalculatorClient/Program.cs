
using System;

Console.WriteLine("================================");
Console.WriteLine("       SMART CALCULATOR");
Console.WriteLine("================================");

try
{
    // Find the registered COM component
    Type calculatorType = Type.GetTypeFromProgID(
        "SmartCalculator.Calculator"
    ) ?? throw new Exception("COM Component not found.");

    // Create an instance of the COM component
    dynamic calculator = Activator.CreateInstance(calculatorType)
        ?? throw new Exception("Could not create calculator instance.");

    Console.WriteLine("\n1. Addition");
    Console.WriteLine("2. Subtraction");
    Console.WriteLine("3. Multiplication");
    Console.WriteLine("4. Division");

    Console.Write("\nEnter your choice: ");
    string? choice = Console.ReadLine();

    Console.Write("Enter first number: ");
    double a = Convert.ToDouble(Console.ReadLine());

    Console.Write("Enter second number: ");
    double b = Convert.ToDouble(Console.ReadLine());

    double result = choice switch
    {
        "1" => calculator.Add(a, b),
        "2" => calculator.Subtract(a, b),
        "3" => calculator.Multiply(a, b),
        "4" => calculator.Divide(a, b),
        _ => throw new Exception("Invalid operation.")
    };

    Console.WriteLine($"\nResult: {result}");
}
catch (Exception ex)
{
    Console.WriteLine($"\nError: {ex.Message}");
}
