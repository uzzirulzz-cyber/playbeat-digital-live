<?php

use App\Http\Controllers\ConsoleController;
use Illuminate\Support\Facades\Route;

Route::get('/', static fn () => redirect('/admin'));

Route::post('payments/verify', [ConsoleController::class, 'verify'])
    ->name('pb.payments.verify');

Route::post('rail/login', [ConsoleController::class, 'railLogin'])
    ->name('pb.rail.login');

Route::post('rail/send', [ConsoleController::class, 'railSend'])
    ->name('pb.rail.send');
