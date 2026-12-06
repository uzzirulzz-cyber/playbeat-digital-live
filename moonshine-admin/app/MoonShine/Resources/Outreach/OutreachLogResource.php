<?php

declare(strict_types=1);

namespace App\MoonShine\Resources\Outreach;

use App\Models\OutreachLog;
use App\MoonShine\Resources\Outreach\Pages\OutreachLogFormPage;
use App\MoonShine\Resources\Outreach\Pages\OutreachLogIndexPage;
use MoonShine\Laravel\Resources\ModelResource;
use MoonShine\MenuManager\Attributes\Group;
use MoonShine\MenuManager\Attributes\Order;
use MoonShine\Support\Attributes\Icon;

/**
 * Outreach log — seeded from download/outreach-drafts/sent-log-*.md.
 * Contains the honest dispatch-1 history: 7 submissions that BOUNCED on DMARC
 * before the DNS fix, then the corrected re-sends.
 *
 * @extends ModelResource<OutreachLog, OutreachLogIndexPage, OutreachLogFormPage, null>
 */
#[Icon('paper-airplane')]
#[Group('PlayBeat Sales', 'briefcase')]
#[Order(12)]
class OutreachLogResource extends ModelResource
{
    protected string $model = OutreachLog::class;

    protected string $column = 'recipient';

    protected bool $simplePaginate = false;

    public function getTitle(): string
    {
        return 'Outreach log';
    }

    public function getSubtitle(): string
    {
        return 'Every outbound message (first-touch, follow-up, quotation) with delivery result. Cap 40–60/day.';
    }

    protected function pages(): array
    {
        return [
            OutreachLogIndexPage::class,
            OutreachLogFormPage::class,
        ];
    }

    protected function search(): array
    {
        return ['lead_id', 'recipient', 'kind', 'message_id'];
    }
}
