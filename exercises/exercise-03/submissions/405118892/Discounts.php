<?php
// فایل: Discounts.php

class NoDiscount implements DiscountInterface
{
    public function apply(float $total): float
    {
        return $total;
    }
}

class PercentDiscount implements DiscountInterface
{
    private float $percent;

    public function __construct(float $percent)
    {
        $this->percent = $percent;
    }

    public function apply(float $total): float
    {
        return $total - ($total * $this->percent / 100);
    }
}