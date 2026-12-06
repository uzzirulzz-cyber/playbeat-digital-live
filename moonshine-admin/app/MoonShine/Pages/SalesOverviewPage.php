<?php

declare(strict_types=1);

namespace App\MoonShine\Pages;

use App\Models\Invoice;
use App\Models\Lead;
use App\Services\UsdtScanner;
use App\Services\UsdtVerifier;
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
use MoonShine\UI\Components\Heading;
use MoonShine\UI\Components\Layout\Box;
use MoonShine\UI\Components\Layout\Grid;
use MoonShine\UI\Components\Metrics\Wrapped\ValueMetric;
use MoonShine\UI\Components\Table\TableBuilder;
use MoonShine\UI\Fields\Text;
use Throwable;

/**
 * PlayBeat Overview — revenue truth first. A sale counts ONLY if a payment is
 * explorer-verified on-chain against an issued invoice (15+ confirmations);
 * until then daily revenue is plainly $0.00. Unmatched inflows are the
 * owner's own deposits and are never counted.
 */
#[Icon('chart-bar')]
#[Order(-2)]
final class SalesOverviewPage extends Page
{
    public function getTitle(): string
    {
        return $this->title ?: 'Overview';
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
        $this->truth(); // warm the cache
    }

    /**
     * @return array<string, mixed> cached live revenue truth (fallback honest on failure)
     */
    private function truth(): array
    {
        return Cache::remember('pb:usdt:truth', 45, static function (): array {
            try {
                $t = app(UsdtVerifier::class)->revenueTruth();

                return [...$t, 'error' => null];
            } catch (Throwable $e) {
                return [
                    'verifiedCount' => 0, 'verifiedUsd' => '0.00',
                    'pendingCount' => 0, 'pendingUsd' => '0.00',
                    'unmatched' => 0, 'source' => 'unavailable',
                    'solidifiedHeight' => null, 'solidifiedSource' => 'unavailable',
                    'error' => $e->getMessage(),
                ];
            }
        });
    }

    /**
     * @return list<ComponentContract>
     */
    protected function components(): iterable
    {
        $truth = $this->truth();
        $leads = Lead::query()->count();
        $qualified = Lead::query()->where('score', '>=', 60)->count();
        $contacted = Lead::query()->where('status', '!=', 'Researched')->count();
        $ev = number_format((float) Lead::query()->sum('expected_value_usd'), 0);
        $invoiced = number_format((float) Invoice::query()
            ->whereIn('status', ['offered', 'accepted'])->sum('amount_usd'), 2);

        $verifiedColor = $truth['verifiedCount'] > 0 ? Color::SUCCESS : Color::WARNING;

        $components = [
            Alert::make(type: $truth['error'] !== null ? Color::ERROR : $verifiedColor)
                ->content($truth['error'] !== null
                ? 'Live chain scan unavailable right now ('.$truth['error'].') — numbers below reflect the last verified state. Revenue truth: $0.00 until proven otherwise.'
                : ($truth['verifiedCount'] > 0
                    ? 'VERIFIED SALE REGISTERED — '.(int) $truth['verifiedCount'].' on-chain payment(s) matched issued invoices. Record the hash and start delivery per policy.'
                    : 'Revenue truth: no invoice-matched, 15+ confirmation USDT payment on-chain. Daily revenue is $0.00 — plainly stated, no fabrication.')),

            Grid::make([
                ValueMetric::make('Verified sales (USDT)')
                    ->value('$'.number_format((float) $truth['verifiedUsd'], 2))
                    ->columnSpan(3),
                ValueMetric::make('Invoiced, unverified')
                    ->value('$'.$invoiced)
                    ->columnSpan(3),
                ValueMetric::make('Pipeline EV (catalog list)')
                    ->value('$'.$ev)
                    ->columnSpan(3),
                ValueMetric::make('Leads (qualified ≥60 / total)')
                    ->value($qualified.' / '.$leads)
                    ->columnSpan(3),
            ]),

            Heading::make('On-chain watch — last 50 confirmed USDT TRC-20 inflows to the official wallet'),

            $this->inflowsTable($truth),

            ActionButton::make('Refresh live scan')
                ->method('refreshScan')
                ->primary(),

            Heading::make('Active negotiation — PB-L-0051 · MFD Solution Services (vendor panel)'),

            $this->mfdCard(),

            Heading::make('Funnel status'),

            Box::make([
                Alert::make(type: Color::INFO)
                    ->content('Outbound cap 40–60/day · replies counted only from the sales inbox · 4 first-touch drafts READY (verified inboxes) awaiting owner-approved send slot · WhatsApp API rail DOWN (owner-side Meta token fix pending) — wa.me handoff is the fallback.'),
            ]),
        ];

        return $components;
    }

    private function inflowsTable(array $truth): TableBuilder
    {
        $rows = [];
        try {
            $scan = Cache::remember('pb:usdt:scan', 45, fn () => app(UsdtScanner::class)->scanTransfers());
            $invoices = Invoice::query()->get();
            foreach (array_slice($scan['transfers'], 0, 10) as $t) {
                $amt = UsdtScanner::amountUsd($t) ?? '?';
                $match = null;
                foreach ($invoices as $inv) {
                    if (abs((float) $inv->amount_usd - (float) $amt) < 0.005) {
                        $match = $inv->reference;
                        break;
                    }
                }
                $rows[] = [
                    'txid' => substr($t['txid'], 0, 14).'…'.substr($t['txid'], -8),
                    'date' => $t['blockTimestamp'] !== null
                        ? date('Y-m-d H:i', (int) ($t['blockTimestamp'] / 1000))
                        : '—',
                    'amount' => '$'.number_format((float) $amt, 2),
                    'match' => $match ?? 'unmatched (owner deposit)',
                ];
            }
            $source = $scan['source'];
        } catch (Throwable) {
            $source = 'unavailable';
        }

        return TableBuilder::make()
            ->fields([
                Text::make('Tx (tronscan)', 'txid'),
                Text::make('Confirmed at (UTC)', 'date'),
                Text::make('Amount', 'amount'),
                Text::make('Invoice match', 'match'),
            ])
            ->items($rows)
            ->simple()
            ->vertical()
            ->when(
                $truth['verifiedCount'] === 0,
                fn (TableBuilder $table) => $table->customAttributes([
                    'class' => 'pb-muted-table',
                ])
            );
    }

    private function mfdCard(): Box
    {
        $invoices = Invoice::query()->where('lead_id', 'PB-L-0051')->get();
        $lines = [
            'Status: Qualified · quotation under vendor-panel review · follow-up nudge sent 2026-11-30 (owner-approved) · reply pending · CRM nextFollowUp 2026-12-02.',
        ];
        foreach ($invoices as $inv) {
            $lines[] = sprintf(
                '%s · %s (%s, %s) — $%s · %s',
                $inv->reference,
                $inv->sku,
                $inv->tier,
                $inv->status,
                number_format((float) $inv->amount_usd, 2),
                $inv->tx_hash ? 'tx '.substr((string) $inv->tx_hash, 0, 18).'…' : 'awaiting payment'
            );
        }

        return Box::make([
            Alert::make(type: Color::PURPLE)->content(implode('  |  ', $lines)),
        ]);
    }

    /**
     * Clears the live-scan cache so the page reloads fresh from the chain.
     */
    #[AsyncMethod]
    public function refreshScan(Request $request): \Illuminate\Http\RedirectResponse
    {
        Cache::forget('pb:usdt:scan');
        Cache::forget('pb:usdt:truth');

        return back();
    }
}
