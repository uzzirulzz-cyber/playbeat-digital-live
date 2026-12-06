<?php

declare(strict_types=1);

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

/**
 * USDT invoice — mirrors download/usdt-invoice-ledger.json.
 * Moves to paid-verified ONLY after on-chain verification (see UsdtVerifier).
 *
 * @property string $reference
 * @property string|null $lead_id
 * @property string|null $company
 * @property string|null $sku
 * @property string|null $tier
 * @property string $amount_usd
 * @property string|null $issued_at
 * @property string $status
 * @property string|null $sent_to
 * @property string|null $quotation_message_id
 * @property string|null $tx_hash
 * @property int|null $confirmations
 * @property \Carbon\CarbonImmutable|null $verified_at
 */
class Invoice extends Model
{
    protected $table = 'invoices';

    protected $fillable = [
        'reference', 'lead_id', 'company', 'sku', 'tier', 'amount_usd',
        'issued_at', 'status', 'sent_to', 'quotation_message_id',
        'tx_hash', 'confirmations', 'verified_at',
    ];

    protected $casts = [
        'amount_usd' => 'decimal:2',
        'issued_at' => 'date:Y-m-d',
        'verified_at' => 'datetime',
        'confirmations' => 'integer',
    ];

    public const OPEN_STATUSES = ['offered', 'accepted'];
}
