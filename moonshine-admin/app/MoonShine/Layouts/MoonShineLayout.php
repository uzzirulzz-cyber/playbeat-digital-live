<?php

declare(strict_types=1);

namespace App\MoonShine\Layouts;

use App\MoonShine\Pages\PaymentsPage;
use App\MoonShine\Pages\SalesOverviewPage;
use App\MoonShine\Pages\WhatsAppRailPage;
use App\MoonShine\Resources\Crm\CrmLeadResource;
use App\MoonShine\Resources\Outreach\OutreachLogResource;
use App\MoonShine\Resources\Payments\PbInvoiceResource;
use MoonShine\Laravel\Layouts\AppLayout;
use MoonShine\ColorManager\Palettes\PurplePalette;
use MoonShine\ColorManager\ColorManager;
use MoonShine\Contracts\ColorManager\ColorManagerContract;
use MoonShine\Contracts\ColorManager\PaletteContract;
use MoonShine\MenuManager\MenuGroup;
use MoonShine\MenuManager\MenuItem;

final class MoonShineLayout extends AppLayout
{
    /**
     * @var null|class-string<PaletteContract>
     */
    protected ?string $palette = PurplePalette::class;

    protected function assets(): array
    {
        return [
            ...parent::assets(),
        ];
    }

    protected function menu(): array
    {
        return [
            MenuItem::make(SalesOverviewPage::class)->icon('chart-bar'),
            MenuItem::make(PaymentsPage::class)->icon('currency-dollar'),
            MenuItem::make(WhatsAppRailPage::class)->icon('chat-bubble-left-right'),

            MenuGroup::make('PlayBeat Sales', [
                MenuItem::make(CrmLeadResource::class)->icon('users'),
                MenuItem::make(PbInvoiceResource::class)->icon('currency-dollar'),
                MenuItem::make(OutreachLogResource::class)->icon('paper-airplane'),
            ])->icon('briefcase'),

            ...parent::menu(),
        ];
    }

    /**
     * @param ColorManager $colorManager
     */
    protected function colors(ColorManagerContract $colorManager): void
    {
        parent::colors($colorManager);

        // MoonShine signature look — palette-driven; override the primary here if wanted:
        // $colorManager->primary('#5e72e4');
    }
}
