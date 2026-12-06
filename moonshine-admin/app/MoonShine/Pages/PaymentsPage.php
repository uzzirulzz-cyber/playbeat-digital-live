<?php

declare(strict_types=1);

namespace App\MoonShine\Pages;

use App\Models\Invoice;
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
use MoonShine\UI\Components\FlexibleRender;
use MoonShine\UI\Components\Heading;
use MoonShine\UI\Components\Layout\Box;
use MoonShine\UI\Components\Table\TableBuilder;
use MoonShine\UI\Fields\Text;
use Throwable;

/**
 * Payments — USDT rail constants, live verify console, invoice ledger and the
 * live inflow watch. Verdicts are computed live from TronGrid/Tronscan with
 * the same rule-by-rule logic as the Argon build. The OFFICIAL go signal for
 * delivery remains the worker endpoint /api/payments/usdt/verify on
 * playbeat.digital; this console is panel-side bookkeeping with identical rules.
 */
#[Icon('currency-dollar')]
#[Order(-1)]
final class PaymentsPage extends Page
{
    public function getTitle(): string
    {
        return $this->title ?: 'Payments · USDT rail';
    }

    /**
     * @return array<string, string>
     */
    public function getBreadcrumbs(): array
    {
        return ['#' => $this->getTitle()];
    }

    /**
     * @return list<ComponentContract>
     */
    protected function components(): iterable
    {
        $components = [
            Alert::make(type: Color::INFO)->content(
                'Verified-sale gate: official USDT TRC-20 contract only → recipient = official wallet → amount == invoiced to the cent → tx SUCCESS → 15+ solidified confirmations → explorer hash is the ONLY proof. Screenshots never count. Unmatched inflows are never revenue.'
            ),

            Heading::make('Official rail constants', 3),
            $this->constantsBox(),

            Heading::make('Verify a transaction (live, rule-by-rule)', 3),
            $this->toastBlock(),
            FlexibleRender::make(
                view('pb.verify-form', ['postUrl' => route('pb.payments.verify')])
            ),

            Heading::make('Invoice ledger', 3),
            $this->ledgerTable(),

            Heading::make('Live inflow watch (last 50 confirmed, official contract filter)', 3),
            $this->inflowsTable(),
            ActionButton::make('Refresh live scan')->method('refreshScan')->primary(),
        ];

        $verdict = session('pb.verify.result');
        if (is_array($verdict)) {
            // place the verdict right after the verify form (before the ledger heading)
            $insertAt = count($components) - 3;
            array_splice($components, $insertAt, 0, $this->verdictBlock($verdict));
        }

        return array_values(array_filter($components, static fn ($c) => $c !== null));
    }

    private function toastBlock(): ?Alert
    {
        $toast = session('pb.toast');
        if (! is_array($toast)) {
            return null;
        }

        return Alert::make(type: $toast['type'] === 'success' ? Color::SUCCESS : ($toast['type'] === 'error' ? Color::ERROR : Color::INFO))
            ->content((string) ($toast['message'] ?? ''));
    }

    private function constantsBox(): Box
    {
        return Box::make([
            Alert::make(type: Color::GRAY)->content(
                'Wallet: '.UsdtScanner::WALLET.
                '  |  Token: USDT (TRC-20) contract '.UsdtScanner::CONTRACT.
                '  |  Minimum confirmations: '.UsdtScanner::MIN_CONF.' solidified'.
                '  |  Reference scheme: PB-YYYYMMDD-NNN, amount matched to the cent'
            ),
        ]);
    }

    /**
     * @param array<string, mixed> $verdict
     */
    private function verdictBlock(array $verdict): array
    {
        $ok = (bool) ($verdict['ok'] ?? false);
        $matchedInvoice = null;
        foreach ($verdict['rules'] ?? [] as $rule) {
            if (str_contains((string) ($rule['rule'] ?? ''), 'Exact amount matches')
                && ($rule['ok'] ?? false) === true
                && str_contains((string) ($rule['detail'] ?? ''), '->')) {
                $ref = trim(explode('->', (string) $rule['detail'])[1] ?? '');
                $matchedInvoice = Invoice::query()->where('reference', trim($ref))->first();
            }
        }

        $block = [
            Alert::make(type: $ok ? Color::SUCCESS : Color::ERROR)->content(
                ($verdict['verdict'] ?? '?').($matchedInvoice !== null && $ok
                    ? ' — you may register this sale: mark '.$matchedInvoice->reference.' paid-verified below.'
                    : ($ok ? '' : ' — do NOT count it as revenue. Check the failing rule below.'))
            ),
            TableBuilder::make()
                ->fields([
                    Text::make('Rule', 'rule'),
                    Text::make('Pass', 'ok'),
                    Text::make('Detail', 'detail'),
                ])
                ->items(collect($verdict['rules'] ?? [])->map(static function (array $r): array {
                    $ok = $r['ok'] ?? null;

                    return [
                        'rule' => (string) $r['rule'],
                        'ok' => $ok === true ? 'PASS' : ($ok === false ? 'FAIL' : 'UNKNOWN'),
                        'detail' => (string) $r['detail'],
                    ];
                })->all())
                ->simple()
                ->vertical(),
            FlexibleRender::make(
                view('pb.explorer-link', ['url' => (string) ($verdict['explorerUrl'] ?? ''), 'txid' => (string) ($verdict['txid'] ?? '')])
            ),
        ];

        if ($ok && $matchedInvoice !== null) {
            $block[] = ActionButton::make('Mark '.$matchedInvoice->reference.' paid-verified')
                ->method('markVerified', params: ['txid' => (string) $verdict['txid']])
                ->primary();
        }

        return $block;
    }

    private function ledgerTable(): TableBuilder
    {
        $rows = Invoice::query()->orderBy('reference')->get()->map(static fn (Invoice $i): array => [
            'reference' => $i->reference,
            'sku' => ($i->sku ?? '').' ('.($i->tier ?? '').')',
            'company' => $i->company ?? '',
            'amount' => '$'.number_format((float) $i->amount_usd, 2),
            'status' => $i->status,
            'tx' => $i->tx_hash ? substr((string) $i->tx_hash, 0, 18).'…' : '—',
        ])->all();

        return TableBuilder::make()
            ->fields([
                Text::make('Reference', 'reference'),
                Text::make('SKU / tier', 'sku'),
                Text::make('Company', 'company'),
                Text::make('Amount', 'amount'),
                Text::make('Status', 'status'),
                Text::make('Tx hash', 'tx'),
            ])
            ->items($rows)
            ->simple()
            ->vertical();
    }

    private function inflowsTable(): TableBuilder
    {
        $rows = [];
        $source = 'unavailable';
        $solid = ['height' => null, 'source' => 'unavailable'];
        try {
            $scan = Cache::remember('pb:usdt:scan', 45, fn () => app(UsdtScanner::class)->scanTransfers());
            $solid = app(UsdtScanner::class)->solidifiedHeight();
            $source = $scan['source'];
            $invoices = Invoice::query()->get();
            foreach (array_slice($scan['transfers'], 0, 15) as $t) {
                $amt = UsdtScanner::amountUsd($t) ?? '?';
                $match = null;
                foreach ($invoices as $inv) {
                    if (abs((float) $inv->amount_usd - (float) $amt) < 0.005) {
                        $match = $inv->reference;
                        break;
                    }
                }
                $conf = null;
                $rows[] = [
                    'txid' => substr($t['txid'], 0, 14).'…'.substr($t['txid'], -8),
                    'amount' => '$'.number_format((float) $amt, 2),
                    'date' => $t['blockTimestamp'] !== null
                        ? date('Y-m-d H:i', (int) ($t['blockTimestamp'] / 1000))
                        : '—',
                    'match' => $match ?? 'unmatched (owner deposit)',
                    'conf' => 'see verify console',
                ];
            }
        } catch (Throwable) {
            $rows = [];
        }

        return TableBuilder::make()
            ->fields([
                Text::make('Tx (tronscan)', 'txid'),
                Text::make('Amount', 'amount'),
                Text::make('Confirmed at (UTC)', 'date'),
                Text::make('Invoice match', 'match'),
                Text::make('Source: '.$source.' · solidified height: '.($solid['height'] ?? 'n/a').' ('.$solid['source'].')', 'conf'),
            ])
            ->items($rows)
            ->simple()
            ->vertical();
    }

    #[AsyncMethod]
    public function refreshScan(Request $request): \Illuminate\Http\RedirectResponse
    {
        Cache::forget('pb:usdt:scan');
        Cache::forget('pb:usdt:truth');

        return back();
    }

    /**
     * Flip an invoice to paid-verified — only after a fresh live verification
     * of the exact txid passes every rule on this very request.
     */
    #[AsyncMethod]
    public function markVerified(Request $request): \Illuminate\Http\RedirectResponse
    {
        $txid = (string) $request->input('txid', '');
        $verdict = app(UsdtVerifier::class)->verify($txid);
        if (! ($verdict['ok'] ?? false)) {
            session()->flash('pb.verify.result', $verdict);
            session()->flash('pb.toast', ['type' => 'error', 'message' => 'On-chain verification did NOT pass — invoice NOT flipped.']);

            return back();
        }

        $ref = null;
        foreach ($verdict['rules'] as $rule) {
            if (str_contains((string) ($rule['rule'] ?? ''), 'Exact amount matches')) {
                $ref = trim(explode('->', (string) ($rule['detail'] ?? ''))[1] ?? '');
            }
        }
        $invoice = $ref !== null && $ref !== '' ? Invoice::query()->where('reference', $ref)->first() : null;
        if ($invoice === null) {
            session()->flash('pb.toast', ['type' => 'error', 'message' => 'Verified payment does not match an issued invoice — nothing flipped.']);

            return back();
        }

        $solid = app(UsdtScanner::class)->solidifiedHeight();
        $blk = app(UsdtScanner::class)->txBlock($txid);
        $conf = ($solid['height'] !== null && $blk !== null) ? max(0, $solid['height'] - $blk) : null;

        $invoice->update([
            'status' => 'paid-verified',
            'tx_hash' => $txid,
            'confirmations' => $conf,
            'verified_at' => now(),
        ]);

        session()->flash('pb.toast', ['type' => 'success', 'message' => $invoice->reference.' marked paid-verified ($'.number_format((float) $invoice->amount_usd, 2).'). Record the hash in the CRM note and daily report, then start delivery per policy.']);

        return redirect()->to($this->getRoute());
    }
}
