<?php

declare(strict_types=1);

namespace App\Providers;

use App\MoonShine\Pages\PaymentsPage;
use App\MoonShine\Pages\SalesOverviewPage;
use App\MoonShine\Pages\WhatsAppRailPage;
use App\MoonShine\Resources\Crm\CrmLeadResource;
use App\MoonShine\Resources\Outreach\OutreachLogResource;
use App\MoonShine\Resources\Payments\PbInvoiceResource;
use Illuminate\Support\ServiceProvider;
use MoonShine\Contracts\Core\DependencyInjection\CoreContract;
use MoonShine\Laravel\DependencyInjection\MoonShine;
use MoonShine\Laravel\DependencyInjection\MoonShineConfigurator;
use App\MoonShine\Resources\MoonShineUser\MoonShineUserResource;
use App\MoonShine\Resources\MoonShineUserRole\MoonShineUserRoleResource;

class MoonShineServiceProvider extends ServiceProvider
{
    /**
     * @param  CoreContract<MoonShineConfigurator>  $core
     */
    public function boot(CoreContract $core): void
    {
        $core
            ->resources([
                CrmLeadResource::class,
                PbInvoiceResource::class,
                OutreachLogResource::class,
                MoonShineUserResource::class,
                MoonShineUserRoleResource::class,
            ])
            ->pages([
                SalesOverviewPage::class,
                PaymentsPage::class,
                WhatsAppRailPage::class,
                ...$core->getConfig()->getPages(),
            ])
        ;
    }
}
