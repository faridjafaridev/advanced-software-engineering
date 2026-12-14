
#include "EngineeringCalculator.h"
#include <cmath>

const double PI = 3.14159265358979323846;

// Basic Operations

double EngineeringCalculator::add(double a, double b)
{
    return a + b;
}

double EngineeringCalculator::subtract(double a, double b)
{
    return a - b;
}

double EngineeringCalculator::multiply(double a, double b)
{
    return a * b;
}

double EngineeringCalculator::divide(double a, double b)
{
    return a / b;
}

// Power and Root

double EngineeringCalculator::power(double base, double exponent)
{
    return pow(base, exponent);
}

double EngineeringCalculator::squareRoot(double number)
{
    return sqrt(number);
}

// Trigonometric Operations

double EngineeringCalculator::sine(double angle)
{
    return sin(angle * PI / 180.0);
}

double EngineeringCalculator::cosine(double angle)
{
    return cos(angle * PI / 180.0);
}

double EngineeringCalculator::tangent(double angle)
{
    return tan(angle * PI / 180.0);
}

// Logarithmic Operations

double EngineeringCalculator::log(double number)
{
    return log10(number);
}

double EngineeringCalculator::ln(double number)
{
    return log(number);
}

// Other Operations

double EngineeringCalculator::factorial(int number)
{
    double result = 1;

    for (int i = 1; i <= number; i++)
    {
        result *= i;
    }

    return result;
}

double EngineeringCalculator::absolute(double number)
{
    return fabs(number);
}

double EngineeringCalculator::percentage(double number, double percent)
{
    return number * percent / 100.0;
}
