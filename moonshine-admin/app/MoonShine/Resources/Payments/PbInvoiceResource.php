<?php

declare(strict_types=1);

namespace App\MoonShine\Resources\Payments;

use App\Models\Invoice;
use App\MoonShine\Resources\Payments\Pages\PbInvoiceFormPage;
use App\MoonShine\Resources\Payments\Pages\PbInvoiceIndexPage;
use MoonShine\Laravel\Resources\ModelResource;
use MoonShine\MenuManager\Attributes\Group;
use MoonShine\MenuManager\Attributes\Order;
use MoonShine\Support\Attributes\Icon;

/**
 * USDT invoice ledger — seeded from download/usdt-invoice-ledger.json.
 * An invoice becomes paid-verified ONLY via the on-chain verification console
 * (Payments → USDT rail); manual edits here never constitute verification.
 *
 * @extends ModelResource<Invoice, PbInvoiceIndexPage, PbInvoiceFormPage, null>
 */
#[Icon('currency-dollar')]
#[Group('PlayBeat Sales', 'briefcase')]
#[Order(11)]
class PbInvoiceResource extends ModelResource
{
    protected string $model = Invoice::class;

    protected string $column = 'reference';

    protected bool $simplePaginate = false;

    public function getTitle(): string
    {
        return 'Invoice ledger';
    }

    public function getSubtitle(): string
    {
        return 'USDT (TRC-20) invoices. paid-verified is set only by the on-chain console, never by hand.';
    }

    protected function pages(): array
    {
        return [
            PbInvoiceIndexPage::class,
            PbInvoiceFormPage::class,
        ];
    }

    protected function search(): array
    {
        return ['reference', 'company', 'sku', 'sent_to'];
    }
}
