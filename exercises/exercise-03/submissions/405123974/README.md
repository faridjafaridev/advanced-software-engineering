# Simple Component in C++
- نام و نام خانوادگی: محمد مهدی امام هادی
- شمارهی دانشجویی: 405123974
- زبان برنامه نویسی و نسخه: ++C

یک پروژه ساده برای آشنایی با مفهوم **Software Component** در زبان ++C.

در این پروژه یک مولفه ساده به نام `MathLibrary` ساخته‌ایم که وظیفه آن انجام 4 عملیات اصلی ریاضی است. این مولفه به‌صورت یک کتابخانه DLL از برنامه اصلی جدا شده و توسط آن استفاده می‌شود.

## Project Structure

```
SimpleComponent/
│
├── MathLibrary/
│   ├── MathComponent.h
│   └── MathComponent.cpp
│
└── MathApp/
    └── main.cpp
```

## Requirements

- Windows
- Visual Studio یا Visual Studio Code
- Microsoft C++ Compiler (MSVC)

## How to Run

### Visual Studio

1. فایل Solution با پسوند `.sln` را باز کنید.
2. مطمئن شوید Configuration روی `Debug` و Platform روی `x64` قرار دارد.
3. روی پروژه `MathLibrary` راست‌کلیک کنید و گزینه **Build** را بزنید.
4. سپس پروژه `MathApp` را به‌عنوان **Startup Project** انتخاب کنید.
5. پروژه را Build و اجرا کنید.

**نکته:** فایل `MathLibrary.dll` باید در کنار فایل اجرایی `MathApp.exe` قرار داشته باشد.