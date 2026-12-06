<?php

declare(strict_types=1);

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

/**
 * Outreach log entry — mirrors download/outreach-drafts/sent-log-*.md.
 *
 * @property string|null $sent_at
 * @property string|null $lead_id
 * @property string|null $lead_name
 * @property string|null $recipient
 * @property string|null $kind
 * @property string|null $result
 * @property string|null $message_id
 * @property string|null $summary
 */
class OutreachLog extends Model
{
    protected $table = 'outreach_logs';

    protected $fillable = [
        'sent_at', 'lead_id', 'lead_name', 'recipient', 'kind', 'result',
        'message_id', 'summary',
    ];

    protected $casts = [
        'sent_at' => 'date:Y-m-d',
    ];
}
