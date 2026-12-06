<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>@yield('title', 'پروژه‌های درس مهندسی نرم‌افزار') | استاد مجید ابوطالبی</title>
    <meta name="description" content="پروژه‌ها و تمرین‌های درس مهندسی نرم‌افزار، استاد مجید ابوطالبی">

    {{-- فونت وزیرمتن؛ اگر می‌خوای بدون اینترنت هم کار کنه فایل فونت رو لوکال کن --}}
    <link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/vazirmatn@33.0.3/Vazirmatn-font-face.css">
    <link rel="stylesheet" href="{{ asset('css/app.css') }}">
</head>
<body>
    <a class="skip" href="#main">رفتن به محتوا</a>

    <header class="site-header">
        <div class="container bar">
            <a class="brand" href="{{ route('home') }}">
                <svg width="30" height="30" viewBox="0 0 30 30" aria-hidden="true">
                    <rect x="1.5" y="1.5" width="27" height="27" fill="none" stroke="currentColor" stroke-width="2"/>
                    <path d="M1.5 20.5h27M10.5 1.5v27" stroke="currentColor" stroke-width="1.2"/>
                    <rect x="14" y="5" width="11" height="11" fill="#f2a900"/>
                </svg>
                <span>مهندسی نرم‌افزار</span>
            </a>
            <nav aria-label="منوی اصلی">
                <a href="{{ route('home') }}#process">چرخه‌ی نرم‌افزار</a>
                <a href="{{ route('home') }}#projects">پروژه‌ها</a>
                <a href="{{ route('home') }}#book">کتاب درس</a>
            </nav>
        </div>
    </header>

    <main id="main">
        @yield('content')
    </main>

    <footer class="site-footer">
        <div class="container foot-grid">
            <div>
                <p class="foot-title">پروژه‌های درس مهندسی نرم‌افزار</p>
                <p>تمرین‌هایی که در طول ترم، به‌تدریج روی یک پروژه‌ی لاراول توسعه داده می‌شوند.</p>
                <p class="teacher">استاد مجید ابوطالبی</p>
            </div>
            <div>
                <p class="foot-title">دسترسی سریع</p>
                <ul>
                    <li><a href="{{ route('home') }}#process">چرخه‌ی نرم‌افزار</a></li>
                    <li><a href="{{ route('home') }}#projects">پروژه‌ها</a></li>
                    <li><a href="{{ route('home') }}#book">کتاب درس</a></li>
                </ul>
            </div>
            <div>
                <p class="foot-title">منبع اصلی درس</p>
                <p>Software Engineering، ویرایش نهم<br>نوشته‌ی Ian Sommerville</p>
                <a class="foot-dl" href="{{ asset('books/sommerville-software-engineering-9.pdf') }}" download>دانلود کتاب</a>
            </div>
        </div>
        <div class="container copy">
            <span>ساخته‌شده با Laravel {{ app()->version() }}</span>
        </div>
    </footer>
</body>
</html>
