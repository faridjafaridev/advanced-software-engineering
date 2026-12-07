<?php

use App\Http\Controllers\ProductController;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Route;

Route::get('/user', function (Request $request) {
    return $request->user();
})->middleware('auth:sanctum');


Route::get('/products/{id}', [ProductController::class, 'show']);

Route::patch('/products/{id}/decrease', [ProductController::class, 'decrease']);

Route::patch('/products/{id}/increase', [ProductController::class, 'increase']);
