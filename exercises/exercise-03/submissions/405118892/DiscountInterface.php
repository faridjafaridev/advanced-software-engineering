<?php
// فایل: DiscountInterface.php

interface DiscountInterface
{
    public function apply(float $total): float;
}