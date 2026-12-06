<?php

declare(strict_types=1);

namespace App\MoonShine\Resources\Crm;

use App\MoonShine\Resources\Crm\Pages\CrmLeadFormPage;
use App\MoonShine\Resources\Crm\Pages\CrmLeadIndexPage;
use App\Models\Lead;
use MoonShine\Laravel\Resources\ModelResource;
use MoonShine\MenuManager\Attributes\Group;
use MoonShine\MenuManager\Attributes\Order;
use MoonShine\Support\Attributes\Icon;

/**
 * PlayBeat CRM pipeline — 84 leads seeded from download/playbeat-sales-crm.csv.
 * Stage advances here must follow the pipeline rules (facts only, no invention).
 *
 * @extends ModelResource<Lead, CrmLeadIndexPage, CrmLeadFormPage, null>
 */
#[Icon('users')]
#[Group('PlayBeat Sales', 'briefcase')]
#[Order(10)]
class CrmLeadResource extends ModelResource
{
    protected string $model = Lead::class;

    protected string $column = 'business_name';

    protected bool $simplePaginate = false;

    public function getTitle(): string
    {
        return 'CRM pipeline';
    }

    public function getSubtitle(): string
    {
        return 'Leads sourced & scored with the catalog scorecard. Stage advances on verifiable facts only.';
    }

    protected function pages(): array
    {
        return [
            CrmLeadIndexPage::class,
            CrmLeadFormPage::class,
        ];
    }

    protected function search(): array
    {
        return [
            'lead_id',
            'business_name',
            'website',
            'industry',
            'country',
        ];
    }
}
