<?php
// فایل: UserRepositoryInterface.php

interface UserRepositoryInterface
{
    public function save(string $username, string $hash): void;
    public function findHash(string $username): ?string;
    public function exists(string $username): bool;
}
