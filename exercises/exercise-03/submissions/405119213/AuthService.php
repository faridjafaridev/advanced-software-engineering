<?php
// فایل: AuthService.php

require_once 'AuthInterface.php';
require_once 'PasswordHasherInterface.php';
require_once 'UserRepositoryInterface.php';

class AuthService implements AuthInterface
{
    private const MIN_PASSWORD_LENGTH = 6;

    // وابستگی‌ها: از نوع رابط، نه کلاس مشخص (کپسوله‌سازی)
    private PasswordHasherInterface $hasher;
    private UserRepositoryInterface $repository;

    // رابط‌های موردنیاز از طریق سازنده تزریق می‌شوند (Dependency Injection)
    public function __construct(PasswordHasherInterface $hasher, UserRepositoryInterface $repository)
    {
        $this->hasher = $hasher;
        $this->repository = $repository;
    }

    public function register(string $username, string $password): void
    {
        $username = trim($username);
        if ($username === '') {
            throw new InvalidArgumentException("نام کاربری نمی‌تواند خالی باشد");
        }
        $this->validatePassword($password);

        if ($this->repository->exists($username)) {
            throw new RuntimeException("این نام کاربری قبلاً ثبت شده است");
        }

        $this->repository->save($username, $this->hasher->hash($password));
    }

    public function login(string $username, string $password): bool
    {
        $hash = $this->repository->findHash(trim($username));
        if ($hash === null) {
            return false;
        }
        return $this->hasher->verify($password, $hash);
    }

    public function changePassword(string $username, string $oldPassword, string $newPassword): void
    {
        if (!$this->login($username, $oldPassword)) {
            throw new RuntimeException("نام کاربری یا رمز فعلی نادرست است");
        }
        $this->validatePassword($newPassword);
        $this->repository->save(trim($username), $this->hasher->hash($newPassword));
    }

    public function userExists(string $username): bool
    {
        return $this->repository->exists(trim($username));
    }

    private function validatePassword(string $password): void
    {
        if (strlen($password) < self::MIN_PASSWORD_LENGTH) {
            throw new InvalidArgumentException("رمز عبور باید حداقل ۶ کاراکتر باشد");
        }
    }
}
