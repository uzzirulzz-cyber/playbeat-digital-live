<?php

declare(strict_types=1);

namespace App\MoonShine\Resources\Crm\Pages;

use App\Models\Lead;
use App\MoonShine\Resources\Crm\CrmLeadResource;
use MoonShine\Contracts\UI\ComponentContract;
use MoonShine\Contracts\UI\FieldContract;
use MoonShine\Laravel\Pages\Crud\FormPage;
use MoonShine\UI\Components\Alert;
use MoonShine\UI\Components\Layout\Box;
use MoonShine\UI\Components\Layout\Flex;
use MoonShine\UI\Fields\Date;
use MoonShine\UI\Fields\ID;
use MoonShine\UI\Fields\Number;
use MoonShine\UI\Fields\Select;
use MoonShine\UI\Fields\Textarea;
use MoonShine\UI\Fields\Text;

/**
 * @extends FormPage<CrmLeadResource, Lead>
 */
final class CrmLeadFormPage extends FormPage
{
    /**
     * @return list<ComponentContract|FieldContract>
     */
    protected function fields(): iterable
    {
        return [
            Alert::make(type: Color::INFO)
                ->content('Pipeline rule: advance stages only for verifiable facts (replies, owner-reported events, on-chain payments). Never invent replies or sales.'),

            Box::make([
                Flex::make([
                    Text::make('Lead ID', 'lead_id')->required(),
                    Text::make('Business name', 'business_name')->required(),
                ]),

                Flex::make([
                    Text::make('Industry', 'industry'),
                    Text::make('Country', 'country'),
                ]),

                Text::make('Website', 'website'),

                Textarea::make('Contact channel', 'contact_channel')->rows(2),

                Text::make('Decision maker', 'decision_maker'),

                Text::make('Product of interest', 'product_of_interest'),

                Flex::make([
                    Number::make('Score (0–100)', 'score')->min(0)->max(100),
                    Select::make('Stage', 'status')->options(array_combine(Lead::STAGES, Lead::STAGES)),
                ]),

                Flex::make([
                    Date::make('Last contacted', 'last_contacted')->format('Y-m-d'),
                    Date::make('Next follow-up', 'next_follow_up')->format('Y-m-d'),
                ]),

                Number::make('Expected value, USD', 'expected_value_usd')->min(0),

                Textarea::make('Notes (sources & facts)', 'notes')->rows(6),
            ]),
        ];
    }

    /**
     * @param  Lead  $item
     */
    protected function rules(mixed $item): array
    {
        return [
            'lead_id' => 'required|string|max:20',
            'business_name' => 'required|string|max:255',
            'score' => 'nullable|integer|min:0|max:100',
            'status' => 'nullable|string|max:40',
            'expected_value_usd' => 'nullable|integer|min:0',
        ];
    }
}
