@extends('layouts.app')

@section('title', $project['title'] . ' | ' . $student['name'])

@section('content')
<section class="detail">
    <a href="{{ route('home') }}#projects" class="back">← بازگشت به صفحه‌ی اول</a>

    {{-- معرفی پروژه --}}
    <div class="hero__card detail__card">
        <span class="pin__emoji">{{ $project['emoji'] }}</span>
        <span class="pin__num">پروژه {{ $project['number'] }} · درس {{ $course['title'] }}</span>
        <h1>{{ $project['title'] }}</h1>

        @foreach ($project['description'] as $paragraph)
            <p class="hero__lead">{{ $paragraph }}</p>
        @endforeach

        @if (!empty($project['meta']))
            <ul class="info meta">
                @foreach ($project['meta'] as $label => $value)
                    <li><span>{{ $label }}</span> {{ $value }}</li>
                @endforeach
                @if (!empty($project['url']))
                    <li><span>آدرس وب‌سرویس</span>
                        <a class="link" dir="ltr" href="{{ $project['url'] }}" target="_blank" rel="noopener">{{ $project['url'] }}</a>
                    </li>
                @endif
            </ul>
        @endif

        @if (!empty($project['steps']))
            <h3>مراحل انجام کار</h3>
            <ol class="steps">
                @foreach ($project['steps'] as $step)
                    <li>{{ $step }}</li>
                @endforeach
            </ol>
        @endif

        @if (!empty($project['chapter']))
            <div class="chips"><span class="chip">📖 مرتبط با {{ $project['chapter'] }}</span></div>
        @endif
    </div>

    {{-- توضیحات کامل --}}
    @if (!empty($project['sections']))
        <div class="hero__card detail__card block">
            <h2 class="block__title">توضیحات پروژه 📝</h2>

            @foreach ($project['sections'] as $section)
                <div class="doc">
                    <h3>{{ $section['title'] }}</h3>

                    @foreach ($section['paragraphs'] ?? [] as $p)
                        <p>{{ $p }}</p>
                    @endforeach

                    @isset($section['formula'])
                        <div class="formula" dir="ltr">{{ $section['formula'] }}</div>
                    @endisset

                    @if (!empty($section['list']))
                        <ul class="bullets">
                            @foreach ($section['list'] as $item)
                                <li>{{ $item }}</li>
                            @endforeach
                        </ul>
                    @endif

                    @if (!empty($section['table']))
                        <div class="table-wrap">
                            <table class="tbl">
                                <thead>
                                    <tr>@foreach ($section['table']['head'] as $h)<th>{{ $h }}</th>@endforeach</tr>
                                </thead>
                                <tbody>
                                    @foreach ($section['table']['rows'] as $row)
                                        <tr>@foreach ($row as $cell)<td>{{ $cell }}</td>@endforeach</tr>
                                    @endforeach
                                </tbody>
                            </table>
                        </div>
                    @endif

                    @isset($section['note'])
                        <p class="note">💡 {{ $section['note'] }}</p>
                    @endisset
                </div>
            @endforeach
        </div>
    @endif

    {{-- کد پروژه --}}
    @if (!empty($project['code']))
        <div class="hero__card detail__card block">
            <h2 class="block__title">{{ $project['code_title'] ?? 'کد پروژه' }} 💻</h2>
            <pre class="code" dir="ltr">{{ $project['code'] }}</pre>
        </div>
    @endif

    {{-- نمونه درخواست‌ها --}}
    @if (!empty($project['examples']))
        <div class="hero__card detail__card block">
            <h2 class="block__title">نمونه‌ی درخواست‌ها و خروجی‌ها 🚀</h2>

            <div class="examples">
                @foreach ($project['examples'] as $ex)
                    @php $url = rtrim($project['url'] ?? '', '/') . $ex['path']; @endphp
                    <div class="example">
                        <div class="example__head">
                            <strong>{{ $loop->iteration }}. {{ $ex['title'] }}</strong>
                            <span class="badge {{ $ex['status'] >= 400 ? 'badge--err' : 'badge--ok' }}">HTTP {{ $ex['status'] }}</span>
                        </div>
                        <div class="req" dir="ltr"><b>GET</b>
                            @if (!empty($project['url']))
                                <a href="{{ $url }}" target="_blank" rel="noopener">{{ $url }}</a>
                            @else
                                {{ $ex['path'] }}
                            @endif
                        </div>
                        <pre class="code code--json" dir="ltr">{{ $ex['json'] }}</pre>
                    </div>
                @endforeach
            </div>
        </div>
    @endif

    @if ($others->isNotEmpty())
        <h2 class="section__title">پروژه‌های دیگر</h2>
        <div class="masonry">
            @foreach ($others as $other)
                <a class="pin pin--{{ $loop->iteration % 3 }}" href="{{ route('projects.show', $other['slug']) }}">
                    <span class="pin__emoji">{{ $other['emoji'] }}</span>
                    <span class="pin__num">پروژه {{ $other['number'] }}</span>
                    <h3>{{ $other['title'] }}</h3>
                </a>
            @endforeach
        </div>
    @endif
</section>
@endsection
