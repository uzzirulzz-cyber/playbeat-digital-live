<?php

declare(strict_types=1);

namespace App\MoonShine\Resources\Payments\Pages;

use App\MoonShine\Resources\Payments\PbInvoiceResource;
use MoonShine\Contracts\UI\FieldContract;
use MoonShine\Laravel\Pages\Crud\IndexPage;
use MoonShine\Support\Enums\Color;
use MoonShine\UI\Fields\Date;
use MoonShine\UI\Fields\ID;
use MoonShine\UI\Fields\Number;
use MoonShine\UI\Fields\Text;

/**
 * @extends IndexPage<PbInvoiceResource>
 */
final class PbInvoiceIndexPage extends IndexPage
{
    /**
     * @return list<FieldContract>
     */
    protected function fields(): iterable
    {
        return [
            ID::make()->sortable(),

            Text::make('Reference', 'reference')
                ->badge(color: static fn (mixed $value): Color => Color::PURPLE)
                ->sortable(),

            Text::make('Company', 'company'),

            Text::make('SKU', 'sku'),

            Text::make('Tier', 'tier')
                ->badge(color: static fn (mixed $value): Color => Color::GRAY),

            Number::make('Amount, USD', 'amount_usd')->sortable(),

            Date::make('Issued', 'issued_at')->format('Y-m-d')->sortable(),

            Text::make('Status', 'status')
                ->badge(color: static fn (mixed $value): Color => match ($value) {
                    'paid-verified' => Color::SUCCESS,
                    'accepted' => Color::INFO,
                    'refunded', 'void' => Color::ERROR,
                    default => Color::WARNING, // offered
                })
                ->sortable(),

            Text::make('Tx hash', 'tx_hash'),
        ];
    }

    protected function filters(): iterable
    {
        return [
            \MoonShine\UI\Fields\Select::make('Status', 'status')->options([
                'offered' => 'offered',
                'accepted' => 'accepted',
                'paid-verified' => 'paid-verified',
                'refunded' => 'refunded',
                'void' => 'void',
            ])->nullable(),
        ];
    }
}
