<?php

declare(strict_types=1);

namespace App\MoonShine\Pages;

use App\Services\WorkerRail;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Cache;
use MoonShine\Contracts\UI\ComponentContract;
use MoonShine\Laravel\Pages\Page;
use MoonShine\MenuManager\Attributes\Order;
use MoonShine\Support\Attributes\AsyncMethod;
use MoonShine\Support\Attributes\Icon;
use MoonShine\Support\Enums\Color;
use MoonShine\UI\Components\ActionButton;
use MoonShine\UI\Components\Alert;
use MoonShine\UI\Components\FlexibleRender;
use MoonShine\UI\Components\Heading;
use MoonShine\UI\Components\Layout\Box;
use Throwable;

/**
 * WhatsApp rail — live status from the PlayBeat worker admin endpoint
 * (token server-side: env WORKER_ADMIN_TOKEN or a password exchange cached
 * for 12h). When the rail is DOWN the page says so plainly and shows the
 * owner-side fix steps; wa.me handoff remains the fallback.
 */
#[Icon('chat-bubble-left-right')]
#[Order(0)]
final class WhatsAppRailPage extends Page
{
    public function getTitle(): string
    {
        return $this->title ?: 'WhatsApp rail';
    }

    /**
     * @return array<string, string>
     */
    public function getBreadcrumbs(): array
    {
        return ['#' => $this->getTitle()];
    }

    protected function onLoad(): void
    {
        $this->status();
    }

    /**
     * @return array<string, mixed> cached rail status
     */
    private function status(): array
    {
        return Cache::remember('pb:rail:status', 30, static function (): array {
            try {
                return app(WorkerRail::class)->status();
            } catch (Throwable $e) {
                return ['ok' => false, 'connected' => null, 'upstreamStatus' => null, 'raw' => null, 'error' => $e->getMessage()];
            }
        });
    }

    /**
     * @return list<ComponentContract>
     */
    protected function components(): iterable
    {
        $status = $this->status();
        $connected = $status['connected'];

        $components = [];

        if ($connected === true) {
            $components[] = Alert::make(type: Color::SUCCESS)->content(
                'Rail CONNECTED — the worker reports a live WhatsApp Business session. Sending tools below are active.'
            );
        } elseif ($connected === false) {
            $components[] = Alert::make(type: Color::ERROR)->content(
                'Rail DOWN — the worker reports connected: false. Nothing can be sent through the API right now; the wa.me handoff remains the fallback. Follow the fix steps below (owner-side).'
            );
        } else {
            $components[] = Alert::make(type: Color::WARNING)->content(
                'Rail status UNKNOWN — '.($status['error'] ?? 'worker did not return a connected state.').'
Set WORKER_ADMIN_TOKEN in .env, or use the token exchange below (worker password → 12h session token).'
            );
        }

        $components[] = Heading::make('Rail constants', 3);
        $components[] = Box::make([
            Alert::make(type: Color::GRAY)->content(
                'Worker base: '.app(WorkerRail::class)->base().
                '  |  Status endpoint: GET /api/admin/meta/whatsapp (Bearer session token)'.
                '  |  Send endpoint: POST /api/admin/meta/whatsapp/send'.
                '  |  Token source: .env WORKER_ADMIN_TOKEN or password exchange below (cached 12h, server-side only)'
            ),
        ]);

        $components[] = Heading::make('Connect (owner password → session token)', 3);
        $components[] = FlexibleRender::make(
            view('pb.rail-login', ['postUrl' => route('pb.rail.login')])
        );

        if ($connected === true) {
            $components[] = Heading::make('Send a message through the rail', 3);
            $components[] = FlexibleRender::make(
                view('pb.rail-send', ['postUrl' => route('pb.rail.send')])
            );
        }

        $components[] = Heading::make('If the rail is DOWN — 4-step owner fix (Meta Business Suite)', 3);
        $components[] = Box::make([
            Alert::make(type: Color::WARNING)->content(
                '1. Create/refresh a system-user token with scopes whatsapp_business_messaging + whatsapp_business_management (never a user token).'."\n".
                '2. Assign your WhatsApp Business Account (WABA) to that system user.'."\n".
                '3. Copy the Phone Number ID into the worker Integrations > Meta settings.'."\n".
                '4. Re-run this page (Refresh) — connected must read true before any send attempt.'
            ),
        ]);

        $components[] = ActionButton::make('Refresh rail status')->method('refreshRail')->primary();

        $toast = session('pb.toast');
        if (is_array($toast)) {
            array_splice($components, 1, 0, [
                Alert::make(type: $toast['type'] === 'success' ? Color::SUCCESS : ($toast['type'] === 'error' ? Color::ERROR : Color::INFO))
                    ->content((string) ($toast['message'] ?? '')),
            ]);
        }

        return $components;
    }

    #[AsyncMethod]
    public function refreshRail(Request $request): \Illuminate\Http\RedirectResponse
    {
        Cache::forget('pb:rail:status');

        return back();
    }
}
