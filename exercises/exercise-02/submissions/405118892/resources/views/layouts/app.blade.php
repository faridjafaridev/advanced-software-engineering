<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>@yield('title', 'مهندسی نرم‌افزار | ' . $student['name'])</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;500;700&family=Playfair+Display:ital,wght@1,500&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="{{ asset('css/style.css') }}">
</head>
<body>

    <header class="nav">
        <a href="{{ route('home') }}" class="nav__brand">✿ {{ $student['name'] }}</a>
        <nav class="nav__links">
            <a href="{{ route('home') }}#projects">پروژه‌ها</a>
            <a href="{{ route('home') }}#chapters">فصل‌ها</a>
        </nav>
    </header>

    <main>
        @yield('content')
    </main>

    <footer class="footer">
        <svg class="footer__wave" viewBox="0 0 1440 90" preserveAspectRatio="none" aria-hidden="true">
            <path d="M0,40 C240,100 480,0 720,40 C960,80 1200,10 1440,50 L1440,90 L0,90 Z"></path>
        </svg>
        <div class="footer__body">
            <p class="footer__script">made with love</p>
            <h3>{{ $student['name'] }}</h3>
            <p>{{ $student['degree'] }} · {{ $student['university'] }}</p>
            <p>درس {{ $course['title'] }} · {{ $course['professor'] }}</p>
            <div class="footer__dots"><span></span><span></span><span></span></div>
            <small>© {{ date('Y') }} · ساخته‌شده با ♡ و Laravel</small>
        </div>
    </footer>

    <script src="{{ asset('js/app.js') }}"></script>
</body>
</html>
