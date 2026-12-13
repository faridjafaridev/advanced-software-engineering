<?php
// فایل: PasswordHasherInterface.php

interface PasswordHasherInterface
{
    public function hash(string $password): string;
    public function verify(string $password, string $hash): bool;
}
