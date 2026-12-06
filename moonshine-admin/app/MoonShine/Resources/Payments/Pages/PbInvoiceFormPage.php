<?php

declare(strict_types=1);

namespace App\MoonShine\Resources\Payments\Pages;

use App\MoonShine\Resources\Payments\PbInvoiceResource;
use MoonShine\Contracts\UI\ComponentContract;
use MoonShine\Contracts\UI\FieldContract;
use MoonShine\Laravel\Pages\Crud\FormPage;
use MoonShine\Support\Enums\Color;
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
 * @extends FormPage<PbInvoiceResource, \App\Models\Invoice>
 */
final class PbInvoiceFormPage extends FormPage
{
    /**
     * @return list<ComponentContract|FieldContract>
     */
    protected function fields(): iterable
    {
        return [
            Alert::make(type: Color::WARNING)
                ->content('USDT policy: only the official TRC-20 contract to the official wallet, exact amount to the cent, 15+ solidified confirmations, explorer hash as proof. Screenshots never count. "paid-verified" is set by the Payments console only.'),

            Box::make([
                Flex::make([
                    Text::make('Reference', 'reference')->required(),
                    Text::make('Lead ID', 'lead_id'),
                ]),

                Flex::make([
                    Text::make('Company', 'company'),
                    Text::make('SKU', 'sku'),
                ]),

                Flex::make([
                    Text::make('Tier', 'tier'),
                    Number::make('Amount, USD', 'amount_usd')->required()->min(0)->step(0.01),
                ]),

                Flex::make([
                    Date::make('Issued at', 'issued_at')->format('Y-m-d'),
                    Select::make('Status', 'status')->options([
                        'offered' => 'offered',
                        'accepted' => 'accepted',
                        'paid-verified' => 'paid-verified (on-chain console only)',
                        'refunded' => 'refunded',
                        'void' => 'void',
                    ]),
                ]),

                Text::make('Sent to', 'sent_to'),

                Text::make('Quotation Message-ID', 'quotation_message_id'),

                Text::make('Tx hash (explorer proof)', 'tx_hash'),

                Number::make('Confirmations at verification', 'confirmations')->min(0),
            ]),
        ];
    }

    protected function rules(mixed $item): array
    {
        return [
            'reference' => 'required|string|max:40',
            'amount_usd' => 'required|numeric|min:0',
            'status' => 'nullable|string|max:30',
        ];
    }
}
