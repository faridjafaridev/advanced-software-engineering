<?php

use Illuminate\Support\Facades\Route;

Route::view('/', 'home')->name('home');

// صفحه‌ی هر پروژه: resources/views/projects/{slug}.blade.php
Route::get('/projects/{slug}', function (string $slug) {
    abort_unless(view()->exists("projects.$slug"), 404);

    return view("projects.$slug");
})->where('slug', '[a-z0-9\-]+')->name('projects.show');
