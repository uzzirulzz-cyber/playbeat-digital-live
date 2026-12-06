<?php

declare(strict_types=1);

namespace App\Http\Controllers;

use App\Services\WorkerRail;
use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\Routing\Controller as BaseController;
use Illuminate\Support\Facades\Cache;

/**
 * Plain form-POST controller for the panel consoles (verify / rail login /
 * rail send). Every action re-checks facts server-side and redirects back
 * with a flash message — nothing here can fabricate a result.
 */
final class ConsoleController extends BaseController
{
    public function __construct()
    {
        $this->middleware(\MoonShine\Laravel\Http\Middleware\Authenticate::class);
    }

    public function verify(Request $request): RedirectResponse
    {
        $data = $request->validate([
            'txid' => 'required|string|max:80',
        ]);

        $verdict = app(\App\Services\UsdtVerifier::class)->verify($data['txid']);

        return back()->with('pb.verify.result', $verdict);
    }

    public function railLogin(Request $request): RedirectResponse
    {
        $data = $request->validate([
            'password' => 'required|string|max:200',
        ]);

        $result = app(WorkerRail::class)->login($data['password']);
        if (! $result['ok'] || $result['token'] === null) {
            return back()->with('pb.toast', [
                'type' => 'error',
                'message' => $result['error'] ?? 'Worker did not return a session token.',
            ]);
        }

        Cache::put('pb:rail:token', $result['token'], now()->addHours(12));
        Cache::forget('pb:rail:status');

        return back()->with('pb.toast', [
            'type' => 'success',
            'message' => 'Worker session token stored server-side (12h). Rail status refreshed.',
        ]);
    }

    public function railSend(Request $request): RedirectResponse
    {
        $data = $request->validate([
            'to' => 'required|string|max:40',
            'text' => 'required|string|max:4096',
        ]);

        $token = (string) (Cache::get('pb:rail:token') ?? config('services.worker.token'));
        if ($token === '') {
            return back()->with('pb.toast', [
                'type' => 'error',
                'message' => 'No worker session token — connect first.',
            ]);
        }

        $status = app(WorkerRail::class)->status($token);
        if ($status['connected'] !== true) {
            return back()->with('pb.toast', [
                'type' => 'error',
                'message' => 'Rail is DOWN (connected: '.var_export($status['connected'], true).') — message NOT sent. Fix the Meta token first or use the wa.me handoff.',
            ]);
        }

        $result = app(WorkerRail::class)->send($token, $data['to'], $data['text']);
        if ($result['ok']) {
            return back()->with('pb.toast', [
                'type' => 'success',
                'message' => 'Message submitted to the worker rail.',
            ]);
        }

        return back()->with('pb.toast', [
            'type' => 'error',
            'message' => $result['error'] ?? 'Worker rejected the send.',
        ]);
    }
}
