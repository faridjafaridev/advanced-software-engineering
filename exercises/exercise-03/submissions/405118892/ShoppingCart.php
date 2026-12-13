<?php
// فایل: ShoppingCart.php

require_once 'CartInterface.php';
require_once 'DiscountInterface.php';

class ShoppingCart implements CartInterface
{
    // داده‌های داخلی: از بیرون قابل دسترسی نیستند (کپسوله‌سازی)
    private array $items = [];
    private DiscountInterface $discount;

    // رابط موردنیاز از طریق سازنده تزریق می‌شود (Dependency Injection)
    public function __construct(DiscountInterface $discount)
    {
        $this->discount = $discount;
    }

    public function addItem(string $name, float $price, int $quantity = 1): void
    {
        if ($price < 0 || $quantity < 1) {
            throw new InvalidArgumentException("قیمت یا تعداد نامعتبر است");
        }

        if (isset($this->items[$name])) {
            $this->items[$name]['quantity'] += $quantity;
        } else {
            $this->items[$name] = ['price' => $price, 'quantity' => $quantity];
        }
    }

    public function removeItem(string $name): void
    {
        unset($this->items[$name]);
    }

    public function getTotal(): float
    {
        $total = 0;
        foreach ($this->items as $item) {
            $total += $item['price'] * $item['quantity'];
        }
        return $this->discount->apply($total);
    }

    public function getItems(): array
    {
        return $this->items;
    }

    public function clear(): void
    {
        $this->items = [];
    }
}