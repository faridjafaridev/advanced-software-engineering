#pragma once

class EngineeringCalculator
{
public:

    // Basic Operations
    double add(double a, double b);
    double subtract(double a, double b);
    double multiply(double a, double b);
    double divide(double a, double b);

    // Power and Root
    double power(double base, double exponent);
    double squareRoot(double number);

    // Trigonometric Operations
    double sine(double angle);
    double cosine(double angle);
    double tangent(double angle);

    // Logarithmic Operations
    double log(double number);
    double ln(double number);

    // Other Operations
    double factorial(int number);
    double absolute(double number);
    double percentage(double number, double percent);
};
