<?php

declare(strict_types=1);

namespace App\MoonShine\Resources\Outreach\Pages;

use App\MoonShine\Resources\Outreach\OutreachLogResource;
use MoonShine\Contracts\UI\FieldContract;
use MoonShine\Laravel\Pages\Crud\IndexPage;
use MoonShine\Support\Enums\Color;
use MoonShine\UI\Fields\Date;
use MoonShine\UI\Fields\ID;
use MoonShine\UI\Fields\Text;

/**
 * @extends IndexPage<OutreachLogResource>
 */
final class OutreachLogIndexPage extends IndexPage
{
    /**
     * @return list<FieldContract>
     */
    protected function fields(): iterable
    {
        return [
            ID::make()->sortable(),

            Date::make('Date', 'sent_at')->format('Y-m-d')->sortable(),

            Text::make('Lead', 'lead_id')
                ->badge(color: static fn (mixed $value): Color => Color::GRAY),

            Text::make('Recipient', 'recipient'),

            Text::make('Kind', 'kind'),

            Text::make('Result', 'result')
                ->badge(color: static fn (mixed $value): Color => match ($value) {
                    'SENT', 'DELIVERED' => Color::SUCCESS,
                    'BOUNCED', 'FAILED' => Color::ERROR,
                    default => Color::GRAY,
                })
                ->sortable(),

            Text::make('Message-ID', 'message_id'),
        ];
    }

    protected function filters(): iterable
    {
        return [
            \MoonShine\UI\Fields\Select::make('Result', 'result')->options([
                'SENT' => 'SENT',
                'BOUNCED' => 'BOUNCED',
                'FAILED' => 'FAILED',
                'LOGGED' => 'LOGGED',
            ])->nullable(),
        ];
    }
}
