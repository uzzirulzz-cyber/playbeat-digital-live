<?php

declare(strict_types=1);

namespace App\MoonShine\Resources\Crm\Pages;

use App\Models\Lead;
use App\MoonShine\Resources\Crm\CrmLeadResource;
use MoonShine\Contracts\UI\ComponentContract;
use MoonShine\Contracts\UI\FieldContract;
use MoonShine\Laravel\Pages\Crud\IndexPage;
use MoonShine\Support\Enums\Color;
use MoonShine\UI\Fields\Date;
use MoonShine\UI\Fields\ID;
use MoonShine\UI\Fields\Number;
use MoonShine\UI\Fields\Select;
use MoonShine\UI\Fields\Text;

/**
 * @extends IndexPage<CrmLeadResource>
 */
final class CrmLeadIndexPage extends IndexPage
{
    /**
     * @return list<FieldContract>
     */
    protected function fields(): iterable
    {
        return [
            ID::make()->sortable(),

            Text::make('Lead ID', 'lead_id')
                ->badge(color: static fn (mixed $value): Color => Color::GRAY)
                ->sortable(),

            Text::make('Business', 'business_name')->sortable(),

            Text::make('Country', 'country')
                ->badge(color: static fn (mixed $value): Color => Color::BLUE),

            Text::make('Industry', 'industry'),

            Text::make('Product of interest', 'product_of_interest'),

            Number::make('Score', 'score')
                ->badge(color: static fn (mixed $value): Color => match (true) {
                    (int) $value >= 80 => Color::SUCCESS,
                    (int) $value >= 60 => Color::WARNING,
                    (int) $value >= 40 => Color::INFO,
                    default => Color::GRAY,
                })
                ->sortable(),

            Text::make('Status', 'status')
                ->badge(color: static fn (mixed $value): Color => match ($value) {
                    'Qualified', 'Interested' => Color::SUCCESS,
                    'Contacted', 'Demo scheduled', 'Proposal submitted', 'Negotiation' => Color::WARNING,
                    'Payment pending', 'Payment confirmed' => Color::PURPLE,
                    'Delivery in progress', 'Delivered', 'Completed' => Color::GREEN,
                    default => Color::GRAY,
                })
                ->sortable(),

            Date::make('Next follow-up', 'next_follow_up')
                ->format('Y-m-d')
                ->sortable(),

            Number::make('EV, USD', 'expected_value_usd')
                ->sortable(),
        ];
    }

    /**
     * @return list<ComponentContract>
     */
    protected function filters(): iterable
    {
        return [
            Select::make('Stage', 'status')
                ->options(array_combine(Lead::STAGES, Lead::STAGES))
                ->nullable(),

            Select::make('Country', 'country')
                ->options(
                    Lead::query()->select('country')
                        ->whereNotNull('country')->where('country', '!=', '')
                        ->distinct()->orderBy('country')
                        ->pluck('country', 'country')->all()
                )
                ->nullable(),
        ];
    }
}
