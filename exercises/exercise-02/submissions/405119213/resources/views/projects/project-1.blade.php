@extends('layouts.app')

@section('title', 'پروژه‌ی اول: وب‌سرویس حسابگر')

@section('content')
<link rel="stylesheet" href="{{ asset('css/project.css') }}">

@php
    $base = 'https://mehrdad.manirazzaghi.ir';
    $code = file_get_contents(resource_path('code/mehrdadapi.php.txt'));
    $lines = preg_split('/\R/', rtrim($code));

    $samples = [
        [
            'title' => 'صفحه‌ی خوش‌آمدگویی',
            'query' => '',
            'status' => 200,
            'json' => '{
    "service": "وب‌سرویس حسابگر مهرداد",
    "message": "به وب‌سرویس حسابگر مهرداد خوش آمدید",
    "status": "success",
    "available_operations": [
        "add",
        "subtract",
        "multiply",
        "divide"
    ],
    "example": "?action=add&a=10&b=20"
}',
        ],
        [
            'title' => 'جمع: ۱۰ + ۲۰',
            'query' => '?action=add&a=10&b=20',
            'status' => 200,
            'json' => '{
    "service": "وب‌سرویس حسابگر مهرداد",
    "operation": "جمع",
    "input": {
        "a": 10.0,
        "b": 20.0
    },
    "result": 30.0,
    "status": "success"
}',
        ],
        [
            'title' => 'تفریق: ۲۰ − ۵',
            'query' => '?action=subtract&a=20&b=5',
            'status' => 200,
            'json' => '{
    "service": "وب‌سرویس حسابگر مهرداد",
    "operation": "تفریق",
    "input": {
        "a": 20.0,
        "b": 5.0
    },
    "result": 15.0,
    "status": "success"
}',
        ],
        [
            'title' => 'ضرب: ۴ × ۶',
            'query' => '?action=multiply&a=4&b=6',
            'status' => 200,
            'json' => '{
    "service": "وب‌سرویس حسابگر مهرداد",
    "operation": "ضرب",
    "input": {
        "a": 4.0,
        "b": 6.0
    },
    "result": 24.0,
    "status": "success"
}',
        ],
        [
            'title' => 'تقسیم: ۲۰ ÷ ۴',
            'query' => '?action=divide&a=20&b=4',
            'status' => 200,
            'json' => '{
    "service": "وب‌سرویس حسابگر مهرداد",
    "operation": "تقسیم",
    "input": {
        "a": 20.0,
        "b": 4.0
    },
    "result": 5.0,
    "status": "success"
}',
        ],
        [
            'title' => 'خطا: ورودی غیرعددی',
            'query' => '?action=add&a=abc&b=2',
            'status' => 400,
            'json' => '{
    "status": "error",
    "message": "Please enter two valid numbers."
}',
        ],
        [
            'title' => 'خطا: تقسیم بر صفر',
            'query' => '?action=divide&a=10&b=0',
            'status' => 400,
            'json' => '{
    "status": "error",
    "message": "Division by zero is not allowed."
}',
        ],
        [
            'title' => 'خطا: عملیات ناشناخته',
            'query' => '?action=power&a=2&b=3',
            'status' => 404,
            'json' => '{
    "status": "error",
    "message": "Unknown operation."
}',
        ],
    ];
@endphp

{{-- ───────── سربرگ ───────── --}}
<section class="pj-head">
    <div class="container">
        <a class="back" href="{{ route('home') }}#projects">بازگشت به پروژه‌ها</a>
        <h1>پروژه‌ی اول: وب‌سرویس حسابگر مهرداد</h1>
        <dl class="pj-meta">
            <div><dt>ارائه‌دهنده</dt><dd>مهرداد تقی‌زاده</dd></div>
            <div><dt>استاد</dt><dd>مجید ابوطالبی</dd></div>
            <div><dt>زبان</dt><dd>PHP</dd></div>
            <div><dt>فرمت خروجی</dt><dd>JSON</dd></div>
            <div><dt>تاریخ</dt><dd>آذر ۱۴۰۵</dd></div>
        </dl>
        <a class="btn btn-primary" href="{{ $base }}" target="_blank" rel="noopener">باز کردن وب‌سرویس</a>
    </div>
</section>

{{-- ───────── توضیحات ───────── --}}
<section class="pj-sec" id="about">
    <div class="container">
        <h2>معرفی پروژه</h2>
        <p>
            هدف این پروژه طراحی و پیاده‌سازی یک وب‌سرویس ساده با PHP است.
            این وب‌سرویس چهار عمل اصلی ریاضی را انجام می‌دهد: جمع، تفریق، ضرب و تقسیم.
            کاربر با ارسال یک درخواست از طریق آدرس اینترنتی (URL)، نوع عملیات و دو عدد را می‌فرستد
            و نتیجه را به‌صورت JSON دریافت می‌کند.
        </p>

        <div class="pj-cols">
            <div>
                <h3>فناوری‌های استفاده‌شده</h3>
                <ul class="pj-list">
                    <li><strong>PHP:</strong> پیاده‌سازی منطق اصلی وب‌سرویس</li>
                    <li><strong>JSON:</strong> قالب استاندارد پاسخ‌ها</li>
                    <li><strong>HTTP:</strong> پروتکل دریافت درخواست و ارسال پاسخ</li>
                    <li><strong>هاست و دامنه:</strong> دسترسی به وب‌سرویس از طریق اینترنت</li>
                </ul>

                <h3>نحوه‌ی استفاده</h3>
                <p>اطلاعات از طریق سه پارامتر در آدرس ارسال می‌شود:</p>
                <ul class="pj-list">
                    <li><code dir="ltr">action</code>: نوع عملیات</li>
                    <li><code dir="ltr">a</code>: عدد اول</li>
                    <li><code dir="ltr">b</code>: عدد دوم</li>
                </ul>
                <p style="margin-top:.8rem">مثال: <a class="pj-url" style="display:inline" href="{{ $base }}/?action=add&a=10&b=20" target="_blank" rel="noopener">{{ $base }}/?action=add&amp;a=10&amp;b=20</a></p>
            </div>

            <div>
                <h3>عملیات پشتیبانی‌شده</h3>
                <table class="pj-table">
                    <thead><tr><th>مقدار action</th><th>عملکرد</th></tr></thead>
                    <tbody>
                        <tr><td><code>add</code></td><td>جمع دو عدد</td></tr>
                        <tr><td><code>subtract</code></td><td>تفریق دو عدد</td></tr>
                        <tr><td><code>multiply</code></td><td>ضرب دو عدد</td></tr>
                        <tr><td><code>divide</code></td><td>تقسیم دو عدد</td></tr>
                    </tbody>
                </table>

                <h3>اعتبارسنجی و کدهای HTTP</h3>
                <table class="pj-table">
                    <thead><tr><th>کد</th><th>توضیح</th></tr></thead>
                    <tbody>
                        <tr><td><code>200</code></td><td>اجرای موفق درخواست</td></tr>
                        <tr><td><code>400</code></td><td>ورودی نامعتبر یا تقسیم بر صفر</td></tr>
                        <tr><td><code>404</code></td><td>عملیات ناشناخته</td></tr>
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</section>

{{-- ───────── کد ───────── --}}
<section class="pj-sec" id="code">
    <div class="container">
        <h2>کد پروژه</h2>
        <p>تمام وب‌سرویس در یک فایل PHP نوشته شده است.</p>

        <div class="pj-code-wrap">
            <div class="pj-code-bar">
                <span>mehrdadapi.php</span>
                <button class="pj-copy" type="button" id="copy-code">کپی کد</button>
            </div>
            <pre class="pj-code" id="code-block" tabindex="0"><code>@foreach ($lines as $line)<span class="ln">{{ $line }}</span>@endforeach</code></pre>
        </div>

        <h3>کد چطور کار می‌کند؟</h3>
        <ol class="pj-steps">
            <li><span class="n">۱</span><div><strong>آماده‌سازی پاسخ.</strong> هدر JSON تنظیم می‌شود و تابع <code dir="ltr">sendResponse</code> پاسخ و کد HTTP را می‌فرستد و برنامه را تمام می‌کند.</div></li>
            <li><span class="n">۲</span><div><strong>خواندن ورودی.</strong> مقدار <code dir="ltr">action</code>، <code dir="ltr">a</code> و <code dir="ltr">b</code> از آدرس خوانده می‌شود.</div></li>
            <li><span class="n">۳</span><div><strong>صفحه‌ی خوش‌آمدگویی.</strong> اگر <code dir="ltr">action</code> خالی باشد، فهرست عملیات و یک مثال نمایش داده می‌شود.</div></li>
            <li><span class="n">۴</span><div><strong>اعتبارسنجی.</strong> اگر <code dir="ltr">a</code> یا <code dir="ltr">b</code> عدد نباشد، خطای ۴۰۰ برمی‌گردد.</div></li>
            <li><span class="n">۵</span><div><strong>انجام عملیات.</strong> با <code dir="ltr">switch</code> عملیات انتخاب می‌شود. تقسیم بر صفر خطای ۴۰۰ و عملیات ناشناخته خطای ۴۰۴ می‌دهد.</div></li>
        </ol>
    </div>
</section>

{{-- ───────── نمونه خروجی‌ها ───────── --}}
<section class="pj-sec" id="samples">
    <div class="container">
        <h2>نمونه خروجی‌ها</h2>
        <p>
            هر نمونه آدرس درخواست، خروجی JSON و کد وضعیت HTTP را نشان می‌دهد.
            با کلیک روی آدرس، همان درخواست روی وب‌سرویس واقعی اجرا می‌شود.
        </p>

        <div class="pj-samples">
            @foreach ($samples as $s)
                <article class="pj-sample">
                    <header>
                        <h3>{{ $s['title'] }}</h3>
                        <a class="pj-url" href="{{ $base }}/{{ $s['query'] }}" target="_blank" rel="noopener">{{ $base }}/{{ $s['query'] }}</a>
                    </header>
                    <pre class="pj-json">{{ $s['json'] }}</pre>
                    <div class="pj-status">
                        <span>کد وضعیت</span>
                        <span class="pj-code-badge {{ $s['status'] >= 400 ? 'err' : '' }}">{{ $s['status'] }}</span>
                    </div>
                </article>
            @endforeach
        </div>
    </div>
</section>

{{-- ───────── امتحان کن ───────── --}}
<section class="pj-sec" id="try">
    <div class="container">
        <h2>خودت امتحان کن</h2>
        <p>عملیات و دو عدد را انتخاب کن تا آدرس درخواست ساخته شود، بعد آن را روی وب‌سرویس اجرا کن.</p>

        <div class="pj-try">
            <label>عملیات
                <select id="t-action">
                    <option value="add">add (جمع)</option>
                    <option value="subtract">subtract (تفریق)</option>
                    <option value="multiply">multiply (ضرب)</option>
                    <option value="divide">divide (تقسیم)</option>
                </select>
            </label>
            <label>عدد اول <input id="t-a" type="number" step="any" value="10"></label>
            <label>عدد دوم <input id="t-b" type="number" step="any" value="20"></label>
            <a class="btn btn-primary" id="t-go" href="#" target="_blank" rel="noopener">اجرا</a>
        </div>
        <p class="pj-built" id="t-url"></p>
    </div>
</section>

{{-- ───────── نتیجه‌گیری ───────── --}}
<section class="pj-sec" style="border-bottom:0">
    <div class="container">
        <h2>نتیجه‌گیری</h2>
        <p>
            در این پروژه یک وب‌سرویس ساده با PHP طراحی، پیاده‌سازی و روی هاست مستقر شد.
            این پروژه مفاهیم اولیه‌ی ارتباط کلاینت و سرور، پردازش درخواست، اعتبارسنجی ورودی،
            مدیریت خطا با کدهای HTTP و تولید پاسخ استاندارد JSON را نشان می‌دهد.
        </p>
    </div>
</section>

<script>
(function () {
    var base = @json($base);

    // کپی کد
    var btn = document.getElementById('copy-code');
    btn.addEventListener('click', function () {
        var lines = document.querySelectorAll('#code-block .ln');
        var text = Array.prototype.map.call(lines, function (l) { return l.textContent; }).join('\n');
        var done = function () {
            btn.textContent = 'کپی شد';
            setTimeout(function () { btn.textContent = 'کپی کد'; }, 1800);
        };
        if (navigator.clipboard) {
            navigator.clipboard.writeText(text).then(done);
        } else {
            var ta = document.createElement('textarea');
            ta.value = text; document.body.appendChild(ta); ta.select();
            document.execCommand('copy'); document.body.removeChild(ta); done();
        }
    });

    // ساخت لینک آزمایش
    var act = document.getElementById('t-action'),
        a = document.getElementById('t-a'),
        b = document.getElementById('t-b'),
        go = document.getElementById('t-go'),
        out = document.getElementById('t-url');
    function build() {
        var url = base + '/?action=' + encodeURIComponent(act.value) +
                  '&a=' + encodeURIComponent(a.value) + '&b=' + encodeURIComponent(b.value);
        go.href = url;
        out.textContent = url;
    }
    [act, a, b].forEach(function (el) { el.addEventListener('input', build); });
    build();
})();
</script>
@endsection
