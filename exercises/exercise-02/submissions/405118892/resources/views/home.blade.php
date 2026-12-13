@extends('layouts.app')

@section('content')

{{-- معرفی --}}
<section class="hero">
    <div class="hero__card">
        <div class="hero__avatar">آ</div>
        <p class="hero__script">hello, I'm</p>
        <h1>{{ $student['name'] }}</h1>
        <p class="hero__lead">{{ $student['about'] }}</p>
        <div class="chips">
            <span class="chip">🎓 {{ $student['degree'] }}</span>
            <span class="chip">🏛️ {{ $student['university'] }}</span>
        </div>
    </div>

    <div class="hero__card hero__card--soft">
        <p class="hero__script">course</p>
        <h2>درس {{ $course['title'] }}</h2>
        <ul class="info">
            <li><span>استاد</span> {{ $course['professor'] }}</li>
            <li><span>منبع</span> {{ $course['book'] }}</li>
            <li><span>مباحث</span> {{ $course['chapters'] }}</li>
        </ul>
    </div>
</section>

{{-- پروژه‌ها --}}
<section id="projects" class="section">
    <h2 class="section__title">پروژه‌های درس <small>Projects</small></h2>
    <div class="masonry">
        @foreach ($projects as $project)
            <a class="pin pin--{{ $loop->iteration % 3 }}" href="{{ route('projects.show', $project['slug']) }}">
                <span class="pin__emoji">{{ $project['emoji'] }}</span>
                <span class="pin__num">پروژه {{ $project['number'] }}</span>
                <h3>{{ $project['title'] }}</h3>
                <p>{{ $project['summary'] }}</p>
                <span class="pin__more">مشاهده ←</span>
            </a>
        @endforeach
    </div>
</section>

{{-- فصل‌ها --}}
<section id="chapters" class="section">
    <h2 class="section__title">خلاصه‌ی فصل‌های ۱۶ تا ۲۰ <small>Chapters</small></h2>
    <p class="section__hint">روی عنوان هر فصل بزن تا خلاصه‌اش باز شود ✨</p>

    <div class="masonry">
        @foreach ($chapters as $chapter)
            <article class="pin pin--chapter pin--{{ $loop->iteration % 3 }}">
                <button class="chapter__toggle" type="button" aria-expanded="false"
                        aria-controls="chapter-{{ $loop->iteration }}">
                    <span class="pin__emoji">{{ $chapter['emoji'] }}</span>
                    <span class="pin__num">فصل {{ $chapter['number'] }}</span>
                    <span class="chapter__title">{{ $chapter['title'] }}</span>
                    <span class="chapter__en">{{ $chapter['en'] }}</span>
                    <span class="chapter__arrow" aria-hidden="true">＋</span>
                </button>

                <div class="chapter__body" id="chapter-{{ $loop->iteration }}" hidden>
                    <p class="chapter__intro">{{ $chapter['intro'] }}</p>

                    @foreach ($chapter['sections'] as $heading => $text)
                        <h4>{{ $heading }}</h4>
                        <p>{{ $text }}</p>
                    @endforeach

                    <div class="chapter__points">
                        <strong>نکات کلیدی 🌷</strong>
                        <ul>
                            @foreach ($chapter['points'] as $point)
                                <li>{{ $point }}</li>
                            @endforeach
                        </ul>
                    </div>
                </div>
            </article>
        @endforeach
    </div>
</section>

@endsection
