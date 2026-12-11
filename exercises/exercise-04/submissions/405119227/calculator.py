from abc import ABC, abstractmethod


class ICalculator(ABC):
    """رابط مولفه: مشخص می‌کند مولفه چه کارهایی انجام می‌دهد."""

    @abstractmethod
    def add(self, a, b): ...

    @abstractmethod
    def subtract(self, a, b): ...

    @abstractmethod
    def multiply(self, a, b): ...

    @abstractmethod
    def divide(self, a, b): ...


class Calculator(ICalculator):
    """پیاده‌سازی مولفه."""

    def add(self, a, b):
        return a + b

    def subtract(self, a, b):
        return a - b

    def multiply(self, a, b):
        return a * b

    def divide(self, a, b):
        if b == 0:
            raise ValueError("تقسیم بر صفر مجاز نیست")
        return a / b
