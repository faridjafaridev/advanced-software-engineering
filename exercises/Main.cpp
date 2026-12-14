
#include <iostream>
#include "EngineeringCalculator.h"

using namespace std;

int main()
{
    EngineeringCalculator calc;

    int choice;

    double a, b;

    while (true)
    {
        cout << "\n===== ENGINEERING CALCULATOR =====\n";

        cout << "1. Addition\n";
        cout << "2. Subtraction\n";
        cout << "3. Multiplication\n";
        cout << "4. Division\n";
        cout << "5. Power\n";
        cout << "6. Square Root\n";
        cout << "7. Sin\n";
        cout << "8. Cos\n";
        cout << "9. Tan\n";
        cout << "10. Log10\n";
        cout << "11. Natural Log (Ln)\n";
        cout << "12. Factorial\n";
        cout << "13. Absolute Value\n";
        cout << "14. Percentage\n";
        cout << "0. Exit\n";

        cout << "\nChoose an operation: ";
        cin >> choice;

        if (choice == 0)
            break;

        switch (choice)
        {
        case 1:
            cout << "Enter two numbers: ";
            cin >> a >> b;
            cout << "Result: " << calc.add(a, b);
            break;

        case 2:
            cout << "Enter two numbers: ";
            cin >> a >> b;
            cout << "Result: " << calc.subtract(a, b);
            break;

        case 3:
            cout << "Enter two numbers: ";
            cin >> a >> b;
            cout << "Result: " << calc.multiply(a, b);
            break;

        case 4:
            cout << "Enter two numbers: ";
            cin >> a >> b;
            cout << "Result: " << calc.divide(a, b);
            break;

        case 5:
            cout << "Enter base and exponent: ";
            cin >> a >> b;
            cout << "Result: " << calc.power(a, b);
            break;

        case 6:
            cout << "Enter a number: ";
            cin >> a;
            cout << "Result: " << calc.squareRoot(a);
            break;

        case 7:
            cout << "Enter angle in degrees: ";
            cin >> a;
            cout << "Result: " << calc.sine(a);
            break;

        case 8:
            cout << "Enter angle in degrees: ";
            cin >> a;
            cout << "Result: " << calc.cosine(a);
            break;

        case 9:
            cout << "Enter angle in degrees: ";
            cin >> a;
            cout << "Result: " << calc.tangent(a);
            break;

        case 10:
            cout << "Enter a number: ";
            cin >> a;
            cout << "Result: " << calc.log(a);
            break;

        case 11:
            cout << "Enter a number: ";
            cin >> a;
            cout << "Result: " << calc.ln(a);
            break;

        case 12:
            cout << "Enter an integer: ";
            cin >> a;
            cout << "Result: " << calc.factorial((int)a);
            break;

        case 13:
            cout << "Enter a number: ";
            cin >> a;
            cout << "Result: " << calc.absolute(a);
            break;

        case 14:
            cout << "Enter number and percentage: ";
            cin >> a >> b;
            cout << "Result: " << calc.percentage(a, b);
            break;

        default:
            cout << "Invalid choice!";
        }

        cout << "\n\n";
    }

    return 0;
}
