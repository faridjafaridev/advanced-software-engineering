<?php
// فایل: Hashers.php

class BcryptHasher implements PasswordHasherInterface
{
    public function hash(string $password): string
    {
        return password_hash($password, PASSWORD_BCRYPT);
    }

    public function verify(string $password, string $hash): bool
    {
        return password_verify($password, $hash);
    }
}

class Sha256Hasher implements PasswordHasherInterface
{
    // قالب خروجی: «نمک:هش»
    public function hash(string $password): string
    {
        $salt = bin2hex(random_bytes(8));
        return $salt . ':' . hash('sha256', $salt . $password);
    }

    public function verify(string $password, string $hash): bool
    {
        $parts = explode(':', $hash, 2);
        if (count($parts) !== 2) {
            return false;
        }
        [$salt, $expected] = $parts;
        return hash_equals($expected, hash('sha256', $salt . $password));
    }
}
