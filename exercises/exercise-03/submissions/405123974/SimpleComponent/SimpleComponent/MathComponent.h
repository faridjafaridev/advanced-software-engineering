#pragma once

#ifdef MATHCOMPONENT_EXPORTS
#define MATH_API __declspec(dllexport)
#else
#define MATH_API __declspec(dllimport)
#endif

class MATH_API MathComponent {
 public:
  int Add(int number1, int number2);
  int Minus(int number1, int number2);
  int Multiplication(int number1, int number2);
  int Division(int number1, int number2);
};