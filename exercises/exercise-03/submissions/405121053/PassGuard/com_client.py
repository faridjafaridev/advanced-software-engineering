"""Sample COM client: uses PassGuard only through its COM interface."""

import win32com.client

guard = win32com.client.Dispatch("PassGuard.Validator")
for password in ["Ab1!", "Password1!", "Blue-Tiger-42x"]:
    print(password, guard.Score(password), guard.Level(password), guard.Problems(password))
