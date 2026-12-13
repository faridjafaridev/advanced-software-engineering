<?php
// فایل: Repositories.php

class InMemoryUserRepository implements UserRepositoryInterface
{
    private array $users = [];

    public function save(string $username, string $hash): void
    {
        $this->users[$username] = $hash;
    }

    public function findHash(string $username): ?string
    {
        return $this->users[$username] ?? null;
    }

    public function exists(string $username): bool
    {
        return isset($this->users[$username]);
    }
}

class JsonFileUserRepository implements UserRepositoryInterface
{
    private string $path;

    public function __construct(string $path)
    {
        $this->path = $path;
    }

    private function load(): array
    {
        if (!file_exists($this->path)) {
            return [];
        }
        $data = json_decode(file_get_contents($this->path), true);
        return is_array($data) ? $data : [];
    }

    public function save(string $username, string $hash): void
    {
        $users = $this->load();
        $users[$username] = $hash;
        file_put_contents(
            $this->path,
            json_encode($users, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT)
        );
    }

    public function findHash(string $username): ?string
    {
        return $this->load()[$username] ?? null;
    }

    public function exists(string $username): bool
    {
        return isset($this->load()[$username]);
    }
}
