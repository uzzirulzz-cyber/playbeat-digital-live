<?php

declare(strict_types=1);

namespace App\Services;

use Illuminate\Support\Facades\Http;
use Throwable;

/**
 * Live on-chain TRC-20 helpers for the verified-sale gate.
 * Truth rules mirrored from scripts/usdt_watch_1129.py and the Argon build's
 * src/lib/sales-rail.ts: official USDT TRC-20 contract only, exact amount to
 * the cent, >= 15 solidified confirmations, explorer hash as the only proof.
 */
final class UsdtScanner
{
    public const WALLET = 'TGTiqyvzVeJ2epbcugsY5o2YdbAX6k4M59';
    public const CONTRACT = 'TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t';
    public const MIN_CONF = 15;

    private const UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36';

    /**
     * @return array{transfers: list<array{txid: string, from: ?string, to: ?string, token: ?string, contract: ?string, decimals: ?int, valueRaw: string, blockTimestamp: ?int}>, source: string}
     */
    public function scanTransfers(): array
    {
        $key = (string) config('services.trongrid.key');

        // TronGrid primary (confirmed + to-wallet only), same filters as the watcher.
        try {
            $res = Http::withHeaders([
                'User-Agent' => self::UA,
                ...($key !== '' ? ['TRON-PRO-API-KEY' => $key] : []),
            ])->timeout(30)->get('https://api.trongrid.io/v1/accounts/'.self::WALLET.'/transactions/trc20', [
                'only_confirmed' => 'true',
                'only_to' => 'true',
                'limit' => 50,
                'contract_address' => self::CONTRACT,
            ]);
            if ($res->successful()) {
                $transfers = [];
                foreach ($res->json('data', []) as $t) {
                    $transfers[] = [
                        'txid' => (string) ($t['transaction_id'] ?? ''),
                        'from' => $t['from'] ?? null,
                        'to' => $t['to'] ?? null,
                        'token' => $t['token_info']['symbol'] ?? null,
                        'contract' => $t['token_info']['address'] ?? null,
                        'decimals' => isset($t['token_info']['decimals']) ? (int) $t['token_info']['decimals'] : null,
                        'valueRaw' => (string) ($t['value'] ?? '0'),
                        'blockTimestamp' => $t['block_timestamp'] ?? null,
                    ];
                }

                return ['transfers' => $transfers, 'source' => 'trongrid'];
            }
        } catch (Throwable) {
            // fall through to Tronscan
        }

        // Tronscan fallback — same endpoint as the watcher script.
        $res = Http::withHeaders(['User-Agent' => self::UA])
            ->timeout(30)
            ->get('https://apilist.tronscanapi.com/api/token_trc20/transfers', [
                'relatedAddress' => self::WALLET,
                'contract_address' => self::CONTRACT,
                'limit' => 50,
                'start' => 0,
            ]);
        $res->throw();
        $transfers = [];
        foreach ($res->json('token_transfers', []) as $t) {
            $transfers[] = [
                'txid' => (string) ($t['transaction_id'] ?? ''),
                'from' => $t['from_address'] ?? null,
                'to' => $t['to_address'] ?? null,
                'token' => $t['tokenInfo']['symbol'] ?? null,
                'contract' => $t['tokenInfo']['contract_address'] ?? null,
                'decimals' => isset($t['tokenInfo']['decimals']) ? (int) $t['tokenInfo']['decimals'] : null,
                'valueRaw' => (string) ($t['quant'] ?? '0'),
                'blockTimestamp' => isset($t['block_ts']) ? (strtotime((string) $t['block_ts']) * 1000) : null,
            ];
        }

        return ['transfers' => $transfers, 'source' => 'tronscan'];
    }

    /**
     * Latest solidified block height with conservative fallbacks.
     *
     * @return array{height: ?int, source: string}
     */
    public function solidifiedHeight(): array
    {
        $key = (string) config('services.trongrid.key');
        $headers = ['User-Agent' => self::UA, ...($key !== '' ? ['TRON-PRO-API-KEY' => $key] : [])];

        try {
            $d = Http::withHeaders($headers)->timeout(30)->get('https://api.trongrid.io/wallet/solidity/now')->json();
            $n = $d['blockHeader']['number'] ?? null;
            if ($n) {
                return ['height' => (int) $n, 'source' => 'trongrid-solidity'];
            }
        } catch (Throwable) {
        }
        try {
            $d = Http::withHeaders($headers)->timeout(30)->get('https://api.trongrid.io/wallet/getnowblock')->json();
            $n = $d['blockHeader']['number'] ?? null;
            if ($n) {
                return ['height' => max(0, ((int) $n) - 30), 'source' => 'trongrid-head-minus-30 (conservative)'];
            }
        } catch (Throwable) {
        }
        try {
            $d = Http::withHeaders(['User-Agent' => self::UA])->timeout(30)
                ->get('https://apilist.tronscanapi.com/api/system/status')->json();
            $n = $d['solidityBlockNum'] ?? $d['latestBlockNum'] ?? null;
            if ($n) {
                return ['height' => max(0, ((int) $n) - 30), 'source' => 'tronscan'];
            }
        } catch (Throwable) {
        }

        return ['height' => null, 'source' => 'unavailable'];
    }

    public function txBlock(string $txid): ?int
    {
        try {
            $key = (string) config('services.trongrid.key');
            $d = Http::withHeaders(['User-Agent' => self::UA, ...($key !== '' ? ['TRON-PRO-API-KEY' => $key] : [])])
                ->timeout(30)
                ->get('https://api.trongrid.io/wallet/gettransactioninfobyid', ['value' => $txid])
                ->json();

            return isset($d['blockNumber']) && $d['blockNumber'] !== null ? (int) $d['blockNumber'] : null;
        } catch (Throwable) {
            return null;
        }
    }

    /**
     * Exact USD amount from a raw TRC-20 value (BCMath, round-half-up to the
     * cent — mirrors Math.round in the verified TS implementation).
     */
    public static function amountUsd(array $transfer): ?string
    {
        $raw = (string) ($transfer['valueRaw'] ?? '');
        if ($raw === '' || ! preg_match('/^\d+$/', $raw)) {
            return null;
        }
        $decimals = (int) ($transfer['decimals'] ?? 6);
        $usd6 = bcdiv($raw, bcpow('10', (string) $decimals), 6);

        // round-half-up to 2 decimals: floor(x*100 + 0.5)/100
        return bcdiv(bcadd(bcmul($usd6, '100', 6), '0.5', 6), '100', 2);
    }
}
