<?php
// فایل: AuthInterface.php

interface AuthInterface
{
    public function register(string $username, string $password): void;
    public function login(string $username, string $password): bool;
    public function changePassword(string $username, string $oldPassword, string $newPassword): void;
    public function userExists(string $username): bool;
}
