<?php

declare(strict_types=1);

namespace App\Services;

use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\Http;
use Throwable;

/**
 * Server-side proxy to the PlayBeat worker admin endpoints (same contract as
 * the Argon build's /api/sales/whatsapp route): keeps the admin session token
 * server-side and normalizes the nested connected state (data.data.connected).
 */
final class WorkerRail
{
    private const UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36';

    public function base(): string
    {
        return rtrim((string) config('services.worker.base', 'https://playbeat.digital'), '/');
    }

    /**
     * Worker rail status. Token resolution order: explicit token -> 12h cached
     * token (password exchange) -> env WORKER_ADMIN_TOKEN.
     *
     * @return array{ok: bool, connected: ?bool, upstreamStatus: ?int, raw: mixed, error: ?string}
     */
    public function status(?string $token = null): array
    {
        $token = $token !== null && $token !== ''
            ? $token
            : (string) (Cache::get('pb:rail:token') ?? config('services.worker.token'));
        if ($token === '') {
            return [
                'ok' => false,
                'connected' => null,
                'upstreamStatus' => null,
                'raw' => null,
                'error' => 'No worker admin token configured. Set WORKER_ADMIN_TOKEN in .env (session token from POST /api/admin/login on the worker).',
            ];
        }

        try {
            $res = Http::withHeaders(['User-Agent' => self::UA, 'Authorization' => 'Bearer '.$token])
                ->timeout(30)
                ->get($this->base().'/api/admin/meta/whatsapp');
            $data = $res->json();
            $connected = data_get($data, 'data.data.connected')
                ?? data_get($data, 'data.connected')
                ?? data_get($data, 'connected');

            return [
                'ok' => $res->successful(),
                'connected' => is_bool($connected) ? $connected : ($connected === null ? null : (bool) $connected),
                'upstreamStatus' => $res->status(),
                'raw' => $data,
                'error' => $res->successful() ? null : 'Worker responded HTTP '.$res->status(),
            ];
        } catch (Throwable $e) {
            return [
                'ok' => false,
                'connected' => null,
                'upstreamStatus' => null,
                'raw' => null,
                'error' => 'Worker unreachable: '.$e->getMessage(),
            ];
        }
    }

    /**
     * Exchange the owner password for a worker session token (server-side only).
     *
     * @return array{ok: bool, token: ?string, error: ?string, raw: mixed}
     */
    public function login(string $password): array
    {
        try {
            $res = Http::withHeaders(['User-Agent' => self::UA])
                ->timeout(30)
                ->acceptJson()
                ->post($this->base().'/api/admin/login', ['password' => $password]);
            $data = $res->json();
            if (! $res->successful()) {
                return ['ok' => false, 'token' => null, 'error' => 'Worker rejected login (HTTP '.$res->status().').', 'raw' => $data];
            }
            $token = data_get($data, 'data.token') ?? data_get($data, 'token') ?? data_get($data, 'data.sessionToken');

            return ['ok' => true, 'token' => $token !== null ? (string) $token : null, 'error' => null, 'raw' => $data];
        } catch (Throwable $e) {
            return ['ok' => false, 'token' => null, 'error' => 'Worker unreachable: '.$e->getMessage(), 'raw' => null];
        }
    }

    /**
     * Send a WhatsApp message through the worker rail (only works when the
     * rail is connected — the status endpoint above is the truth).
     *
     * @return array{ok: bool, error: ?string, raw: mixed}
     */
    public function send(string $token, string $to, string $text): array
    {
        try {
            $res = Http::withHeaders(['User-Agent' => self::UA, 'Authorization' => 'Bearer '.$token])
                ->timeout(30)
                ->acceptJson()
                ->post($this->base().'/api/admin/meta/whatsapp/send', ['to' => $to, 'text' => $text]);
            $data = $res->json();

            return [
                'ok' => $res->successful(),
                'error' => $res->successful() ? null : 'Worker responded HTTP '.$res->status(),
                'raw' => $data,
            ];
        } catch (Throwable $e) {
            return ['ok' => false, 'error' => 'Worker unreachable: '.$e->getMessage(), 'raw' => null];
        }
    }
}
