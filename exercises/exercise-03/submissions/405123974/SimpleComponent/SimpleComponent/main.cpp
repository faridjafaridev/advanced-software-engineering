// SimpleComponent.cpp : This file contains the 'main' function. Program
// execution begins and ends there.
//

#include "MathComponent.h"
#include <iostream>

int main() {
  MathComponent math;

  int result_Add = math.Add(10, 20);
  int result_Minus = math.Minus(10, 20);
  int result_Multiplication = math.Multiplication(10, 20);
  int result_Division = math.Division(20, 10);

  std::cout << "Result Add: " << result_Add << std::endl;
  std::cout << "Result Minus: " << result_Minus << std::endl;
  std::cout << "Result Multiplication: " << result_Multiplication << std::endl;
  std::cout << "Result Division: " << result_Division << std::endl;

  return 0;
}