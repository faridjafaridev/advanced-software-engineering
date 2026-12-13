<?php
// فایل: CartInterface.php

interface CartInterface
{
    public function addItem(string $name, float $price, int $quantity = 1): void;
    public function removeItem(string $name): void;
    public function getTotal(): float;
    public function getItems(): array;
    public function clear(): void;
}