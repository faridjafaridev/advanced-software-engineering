@extends('layouts.app')

@section('content')

{{-- ───────── Hero ───────── --}}
<section class="hero">
    <div class="container hero-grid">
        <div class="hero-text">
            <h1>پروژه‌های درس مهندسی نرم‌افزار</h1>
            <p class="teacher-line">استاد مجید ابوطالبی</p>
            <p class="lead">
                تمرین‌های این درس را یکی‌یکی روی یک پروژه‌ی واحد می‌سازیم:
                از جمع‌آوری نیازمندی‌ها تا طراحی، پیاده‌سازی و آزمون.
            </p>
            <div class="actions">
                <a class="btn btn-primary" href="#projects">مشاهده‌ی پروژه‌ها</a>
                <a class="btn btn-ghost" href="#book">کتاب درس</a>
            </div>
        </div>

        <figure class="blueprint" aria-label="طرح یک معماری سه‌لایه">
            <svg viewBox="0 0 480 420" role="img" aria-labelledby="bp-title">
                <title id="bp-title">نمودار معماری سه‌لایه: واسط کاربری، منطق برنامه و داده</title>
                <defs>
                    <marker id="arr" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto">
                        <path d="M0,0 L9,4.5 L0,9z" fill="#172236"/>
                    </marker>
                </defs>

                <rect class="draw" pathLength="1" x="10" y="10" width="460" height="400" fill="none" stroke="#3f4a5c" stroke-width="1"/>

                {{-- لایه‌ها --}}
                <rect class="draw d1" pathLength="1" x="100" y="40"  width="260" height="72" fill="#fff" fill-opacity=".7" stroke="#172236" stroke-width="2"/>
                <rect class="draw d2" pathLength="1" x="100" y="150" width="260" height="72" fill="#fff" fill-opacity=".7" stroke="#172236" stroke-width="2"/>
                <rect class="draw d3" pathLength="1" x="100" y="260" width="260" height="72" fill="#fff" fill-opacity=".7" stroke="#172236" stroke-width="2"/>

                {{-- فلش‌ها --}}
                <line class="draw d4" pathLength="1" x1="230" y1="112" x2="230" y2="148" stroke="#172236" stroke-width="2" marker-end="url(#arr)"/>
                <line class="draw d4" pathLength="1" x1="230" y1="222" x2="230" y2="258" stroke="#172236" stroke-width="2" marker-end="url(#arr)"/>

                {{-- خط اندازه‌گذاری --}}
                <g class="draw d5" stroke="#3f4a5c" stroke-width="1" fill="none">
                    <path pathLength="1" d="M410 40v292M402 40h16M402 332h16"/>
                </g>

                <rect class="fade" x="352" y="141" width="18" height="18" fill="#f2a900"/>

                <g class="fade" fill="#172236" text-anchor="middle" font-size="17" font-weight="700">
                    <text x="230" y="82">واسط کاربری</text>
                    <text x="230" y="192">منطق برنامه</text>
                    <text x="230" y="302">داده</text>
                </g>
                <g class="fade" fill="#3f4a5c" text-anchor="middle" font-size="12">
                    <text x="230" y="102">Blade</text>
                    <text x="230" y="212">Controller</text>
                    <text x="230" y="322">Model</text>
                </g>
                <text class="fade" x="428" y="190" fill="#3f4a5c" font-size="12" text-anchor="middle" transform="rotate(90 428 190)">معماری لایه‌ای</text>

                {{-- جدول مشخصات نقشه --}}
                <g class="fade">
                    <rect x="230" y="352" width="220" height="44" fill="none" stroke="#3f4a5c" stroke-width="1"/>
                    <path d="M340 352v44" stroke="#3f4a5c"/>
                    <text x="440" y="379" fill="#172236" font-size="13" font-weight="700" text-anchor="start">طرح اولیه</text>
                    <text x="330" y="379" fill="#3f4a5c" font-size="12" text-anchor="start">نسخه ۰٫۱</text>
                </g>
            </svg>
        </figure>
    </div>
</section>

{{-- ───────── چرخه‌ی نرم‌افزار ───────── --}}
<section class="section" id="process">
    <div class="container">
        <h2>چهار کاری که هر پروژه‌ی نرم‌افزاری دارد</h2>
        <p class="section-lead">
            سامرویل فرایند ساخت نرم‌افزار را در چهار فعالیت اصلی خلاصه می‌کند.
            تمرین‌های درس هم هر کدام روی یکی از همین‌ها تمرکز دارند.
        </p>

        <ol class="steps">
            <li>
                <span class="n">۱</span>
                <h3>مشخصات</h3>
                <p>مشخص می‌کنیم سیستم باید چه کاری انجام دهد و با چه محدودیت‌هایی.</p>
            </li>
            <li>
                <span class="n">۲</span>
                <h3>طراحی و پیاده‌سازی</h3>
                <p>ساختار سیستم را طراحی می‌کنیم و آن را به کد تبدیل می‌کنیم.</p>
            </li>
            <li>
                <span class="n">۳</span>
                <h3>اعتبارسنجی</h3>
                <p>بررسی می‌کنیم آنچه ساخته‌ایم همان چیزی است که مشتری می‌خواست.</p>
            </li>
            <li>
                <span class="n">۴</span>
                <h3>تکامل</h3>
                <p>سیستم را با تغییر نیازها اصلاح و گسترش می‌دهیم.</p>
            </li>
        </ol>
    </div>
</section>

{{-- ───────── پروژه‌ها ───────── --}}
<section class="section section-tint" id="projects">
    <div class="container">
        <h2>پروژه‌ها</h2>
        <p class="section-lead">هر تمرینی که استاد بدهد، یک صفحه‌ی جدا اینجا دارد.</p>

        <div class="cards">
            @forelse (config('projects') as $project)
                @php $ready = ($project['status'] ?? 'soon') === 'ready'; @endphp

                @if ($ready)
                    <a class="card" href="{{ route('projects.show', $project['slug']) }}">
                @else
                    <div class="card card-soon">
                @endif
                        <span class="chip {{ $ready ? 'chip-ready' : '' }}">{{ $ready ? 'آماده' : 'به‌زودی' }}</span>
                        <h3>{{ $project['title'] }}</h3>
                        <p>{{ $project['summary'] }}</p>
                        @if ($ready)
                            <span class="card-link">ورود به صفحه‌ی پروژه</span>
                        @endif
                @if ($ready)
                    </a>
                @else
                    </div>
                @endif
            @empty
                <p class="empty">هنوز پروژه‌ای ثبت نشده است. بعد از اولین تمرین، اینجا اضافه می‌شود.</p>
            @endforelse

            <div class="card card-next" aria-hidden="true">
                <h3>پروژه‌ی بعدی</h3>
                <p>با تمرین بعدی استاد، اینجا یک کارت جدید اضافه می‌شود.</p>
            </div>
        </div>
    </div>
</section>

{{-- ───────── کتاب ───────── --}}
<section class="book" id="book">
    <div class="container book-grid">
        <div class="book-cover">
            <img src="{{ asset('images/sommerville-cover.jpg') }}"
                 alt="جلد کتاب Software Engineering نوشته‌ی Ian Sommerville، ویرایش نهم"
                 width="400" height="490" loading="lazy">
        </div>

        <div class="book-text">
            <h2>کتاب مرجع درس: مهندسی نرم‌افزار</h2>
            <p class="book-sub">Software Engineering — Ian Sommerville، ویرایش نهم</p>

            <p>
                این کتاب یکی از شناخته‌شده‌ترین منابع آموزش مهندسی نرم‌افزار در دانشگاه‌های دنیاست.
                سامرویل در آن از مفاهیم پایه مثل فرایند توسعه و مهندسی نیازمندی‌ها شروع می‌کند
                و تا طراحی معماری، آزمون، قابلیت اطمینان و مدیریت پروژه جلو می‌رود.
                مثال‌ها ساده‌اند و بیشتر فصل‌ها مستقیم به تمرین‌های درس ربط پیدا می‌کنند.
            </p>

            <dl class="facts">
                <div><dt>نویسنده</dt><dd>Ian Sommerville</dd></div>
                <div><dt>سال انتشار</dt><dd>۲۰۱۱</dd></div>
                <div><dt>ناشر</dt><dd>Pearson / Addison-Wesley</dd></div>
                <div><dt>ساختار</dt><dd>۲۶ فصل در ۴ بخش</dd></div>
            </dl>

            <p class="parts-title">کتاب از این چهار بخش تشکیل شده است:</p>
            <ol class="parts">
                <li>مقدمه‌ای بر مهندسی نرم‌افزار</li>
                <li>اتکاپذیری و امنیت</li>
                <li>مهندسی نرم‌افزار پیشرفته</li>
                <li>مدیریت نرم‌افزار</li>
            </ol>

            <a class="btn btn-accent" href="{{ asset('books/sommerville-software-engineering-9.pdf') }}" download>
                <svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true"><path d="M10 2v10m0 0l-4-4m4 4l4-4M3 16h14" fill="none" stroke="currentColor" stroke-width="2"/></svg>
                دانلود کتاب (PDF، حدود ۵ مگابایت)
            </a>
        </div>
    </div>
</section>

@endsection
