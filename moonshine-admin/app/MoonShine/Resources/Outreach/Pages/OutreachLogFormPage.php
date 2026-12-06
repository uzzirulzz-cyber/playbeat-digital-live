<?php

declare(strict_types=1);

namespace App\MoonShine\Resources\Outreach\Pages;

use App\MoonShine\Resources\Outreach\OutreachLogResource;
use MoonShine\Contracts\UI\ComponentContract;
use MoonShine\Contracts\UI\FieldContract;
use MoonShine\Laravel\Pages\Crud\FormPage;
use MoonShine\UI\Components\Layout\Box;
use MoonShine\UI\Components\Layout\Flex;
use MoonShine\UI\Fields\Date;
use MoonShine\UI\Fields\ID;
use MoonShine\UI\Fields\Select;
use MoonShine\UI\Fields\Textarea;
use MoonShine\UI\Fields\Text;

/**
 * @extends FormPage<OutreachLogResource, \App\Models\OutreachLog>
 */
final class OutreachLogFormPage extends FormPage
{
    /**
     * @return list<ComponentContract|FieldContract>
     */
    protected function fields(): iterable
    {
        return [
            Box::make([
                Flex::make([
                    Date::make('Date', 'sent_at')->format('Y-m-d'),
                    Text::make('Lead ID', 'lead_id'),
                ]),

                Text::make('Recipient', 'recipient'),

                Text::make('Kind / dispatch', 'kind'),

                Select::make('Result', 'result')->options([
                    'SENT' => 'SENT',
                    'BOUNCED' => 'BOUNCED',
                    'FAILED' => 'FAILED',
                    'DELIVERED' => 'DELIVERED',
                    'LOGGED' => 'LOGGED',
                ]),

                Text::make('Message-ID', 'message_id'),

                Textarea::make('Summary / notes', 'summary')->rows(4),
            ]),
        ];
    }

    protected function rules(mixed $item): array
    {
        return [
            'recipient' => 'nullable|email',
            'result' => 'nullable|string|max:20',
        ];
    }
}
