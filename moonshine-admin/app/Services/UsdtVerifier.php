<?php

declare(strict_types=1);

namespace App\Services;

use App\Models\Invoice;
use App\Models\Lead;
use Illuminate\Support\Facades\Cache;

/**
 * Rule-by-rule verified-sale verdict for a single txid — a faithful port of
 * the Argon build's POST /api/sales/usdt-verify logic. A sale counts ONLY if
 * every rule passes: official contract, official recipient, exact amount
 * match to an issued invoice, collectible status, >= MIN_CONF confirmations.
 */
final class UsdtVerifier
{
    public function __construct(private readonly UsdtScanner $scanner) {}

    /**
     * @return array{txid: string, explorerUrl: string, verdict: string, ok: bool, rules: list<array{rule: string, ok: bool|null, detail: string}>, checkedAt: string}
     */
    public function verify(string $txid): array
    {
        $txid = trim($txid);
        $rules = [];

        if (! preg_match('/^[0-9a-fA-F]{64}$/', $txid)) {
            return [
                'txid' => $txid,
                'explorerUrl' => '',
                'verdict' => 'INVALID INPUT',
                'ok' => false,
                'rules' => [[
                    'rule' => 'Input format',
                    'ok' => false,
                    'detail' => 'txid must be a 64-character TRON transaction hash.',
                ]],
                'checkedAt' => now()->toIso8601String(),
            ];
        }

        $solid = $this->scanner->solidifiedHeight();
        $blk = $this->scanner->txBlock($txid);
        $conf = ($solid['height'] !== null && $blk !== null) ? max(0, $solid['height'] - $blk) : null;

        $rules[] = [
            'rule' => 'Transaction exists on TRON mainnet',
            'ok' => $blk !== null,
            'detail' => $blk !== null
                ? 'Block '.$blk
                : 'No block info returned by TronGrid (wrong hash or not yet included).',
        ];
        $rules[] = [
            'rule' => '>= '.UsdtScanner::MIN_CONF.' solidified confirmations',
            'ok' => $conf !== null ? $conf >= UsdtScanner::MIN_CONF : null,
            'detail' => $conf !== null
                ? $conf.' confirmations (solidified height '.$solid['height'].', source '.$solid['source'].')'
                : 'Solidified height unavailable ('.$solid['source'].') — cannot compute confirmations.',
        ];

        $transfer = null;
        $scanError = null;
        try {
            $scan = Cache::remember('pb:usdt:scan', 45, fn () => $this->scanner->scanTransfers());
            foreach ($scan['transfers'] as $t) {
                if (strcasecmp($t['txid'], $txid) === 0) {
                    $transfer = $t;
                    break;
                }
            }
        } catch (\Throwable $e) {
            $scanError = $e->getMessage();
        }

        if ($transfer !== null) {
            $contractOk = ($transfer['contract'] ?? null) === UsdtScanner::CONTRACT;
            $walletOk = ($transfer['to'] ?? null) === UsdtScanner::WALLET;
            $amt = UsdtScanner::amountUsd($transfer);

            $rules[] = [
                'rule' => 'Token contract is official USDT TRC-20',
                'ok' => $contractOk,
                'detail' => $contractOk ? UsdtScanner::CONTRACT : 'Unexpected contract '.($transfer['contract'] ?? 'n/a'),
            ];
            $rules[] = [
                'rule' => 'Recipient is the official PlayBeat wallet',
                'ok' => $walletOk,
                'detail' => $walletOk ? UsdtScanner::WALLET : 'Unexpected recipient '.($transfer['to'] ?? 'n/a'),
            ];

            $inv = $amt !== null ? $this->matchInvoice($amt) : null;
            $rules[] = [
                'rule' => 'Exact amount matches an issued invoice (to the cent)',
                'ok' => $inv !== null,
                'detail' => $inv !== null
                    ? ($amt ?? '?').' USD -> '.$inv->reference.' ('.$inv->sku.', '.$inv->status.')'
                    : (($amt ?? '?').' USD matches no issued invoice — unmatched inflows are never counted as revenue.'),
            ];
            $rules[] = [
                'rule' => 'Invoice status still collectible (offered/accepted)',
                'ok' => $inv !== null ? in_array($inv->status, Invoice::OPEN_STATUSES, true) : null,
                'detail' => $inv !== null ? 'Invoice status: '.$inv->status : 'n/a',
            ];
        } else {
            $rules[] = [
                'rule' => 'Transfer found in recent wallet inflows',
                'ok' => false,
                'detail' => $scanError !== null
                    ? 'On-chain scan failed ('.$scanError.') — verify hash on tronscan.org.'
                    : 'Tx not among the last 50 confirmed USDT TRC-20 transfers to the official wallet. Wrong hash, wrong token, wrong recipient, or older than the scan window.',
            ];
        }

        $ok = collect($rules)->every(fn (array $r) => $r['ok'] === true);

        return [
            'txid' => $txid,
            'explorerUrl' => 'https://tronscan.org/#/transaction/'.$txid,
            'verdict' => $ok ? 'VERIFIED SALE' : 'NOT A VERIFIED SALE',
            'ok' => $ok,
            'rules' => $rules,
            'checkedAt' => now()->toIso8601String(),
        ];
    }

    /**
     * Exact-to-the-cent match against the invoices table (±$0.005 window).
     */
    public function matchInvoice(string $amountUsd): ?Invoice
    {
        $amt = (float) $amountUsd;
        foreach (Invoice::query()->get() as $invoice) {
            if (abs((float) $invoice->amount_usd - $amt) < 0.005) {
                return $invoice;
            }
        }

        return null;
    }

    /**
     * Live revenue truth: transfers matching issued invoices with MIN_CONF
     * confirmations. Everything else stays $0.00 — unmatched inflows are the
     * owner's own deposits and are NEVER counted as revenue.
     *
     * @return array{verifiedCount: int, verifiedUsd: string, pendingCount: int, pendingUsd: string, unmatched: int, source: string, solidifiedHeight: ?int, solidifiedSource: string}
     */
    public function revenueTruth(): array
    {
        $scan = Cache::remember('pb:usdt:scan', 45, fn () => $this->scanner->scanTransfers());
        $solid = $this->scanner->solidifiedHeight();
        $invoices = Invoice::query()->get();

        $verifiedCount = 0;
        $verifiedUsd = '0.00';
        $pendingCount = 0;
        $pendingUsd = '0.00';
        $unmatched = 0;

        foreach ($scan['transfers'] as $t) {
            if (($t['contract'] ?? null) !== UsdtScanner::CONTRACT) {
                continue;
            }
            $amt = UsdtScanner::amountUsd($t);
            if ($amt === null) {
                continue;
            }
            $inv = $this->matchInvoice($amt);
            if ($inv === null) {
                $unmatched++;

                continue;
            }
            $blk = $this->scanner->txBlock($t['txid']);
            $conf = ($solid['height'] !== null && $blk !== null) ? max(0, $solid['height'] - $blk) : null;
            if ($conf !== null && $conf >= UsdtScanner::MIN_CONF) {
                $verifiedCount++;
                $verifiedUsd = bcadd($verifiedUsd, $amt, 2);
            } else {
                $pendingCount++;
                $pendingUsd = bcadd($pendingUsd, $amt, 2);
            }
        }

        return [
            'verifiedCount' => $verifiedCount,
            'verifiedUsd' => $verifiedUsd,
            'pendingCount' => $pendingCount,
            'pendingUsd' => $pendingUsd,
            'unmatched' => $unmatched,
            'source' => $scan['source'],
            'solidifiedHeight' => $solid['height'],
            'solidifiedSource' => $solid['source'],
        ];
    }

    /**
     * Pipeline EV from the CRM snapshot (catalog intl list prices).
     */
    public static function pipelineEv(): string
    {
        $sum = (float) Lead::query()->sum('expected_value_usd');

        return number_format($sum, 0);
    }
}
