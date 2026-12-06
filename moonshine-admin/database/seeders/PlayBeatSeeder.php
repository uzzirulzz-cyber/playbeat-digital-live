<?php

declare(strict_types=1);

namespace Database\Seeders;

use App\Models\Invoice;
use App\Models\Lead;
use App\Models\OutreachLog;
use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\Hash;
use MoonShine\Laravel\Models\MoonshineUser;
use MoonShine\Laravel\Models\MoonshineUserRole;
use Throwable;

/**
 * Seeds the panel with the REAL PlayBeat data snapshot (generated verbatim
 * from download/ files — see scripts/moonshine_seeddata.py) and the owner's
 * admin account (password hash supplied via env — never stored in code).
 */
final class PlayBeatSeeder extends Seeder
{
    public function run(): void
    {
        // --- admin user (MoonShine auth) ---
        $email = (string) env('PANEL_ADMIN_EMAIL', 'owner@playbeat.digital');
        $hash = (string) env('PANEL_ADMIN_PASSWORD_HASH');
        $plain = (string) env('PANEL_ADMIN_PASSWORD');

        $adminRole = MoonshineUserRole::query()->firstOrCreate(
            ['id' => 1],
            ['name' => 'Admin'],
        );

        if ($hash === '' && $plain === '') {
            $this->command?->warn('No PANEL_ADMIN_PASSWORD(_HASH) in .env — skipping admin user creation.');

            return;
        }

        MoonshineUser::query()->updateOrCreate(
            ['email' => $email],
            [
                'name' => 'PlayBeat Owner',
                'moonshine_user_role_id' => $adminRole->id,
                'password' => $hash !== '' ? $hash : Hash::make($plain, ['cost' => 12]),
            ],
        );

        // --- leads (CRM snapshot) ---
        $leads = $this->data('leads.json');
        $existing = Lead::query()->count();
        if ($existing === 0 && $leads !== []) {
            foreach ($leads as $l) {
                Lead::query()->create($l);
            }
            $this->command?->info('Leads seeded: '.count($leads));
        }

        // --- invoices (USDT ledger snapshot) ---
        $invoices = $this->data('invoices.json');
        if (Invoice::query()->count() === 0) {
            foreach ($invoices as $i) {
                Invoice::query()->create($i);
            }
            $this->command?->info('Invoices seeded: '.count($invoices).' (all status=offered; paid-verified only via on-chain verification)');
        }

        // --- outreach log (sent logs snapshot) ---
        $outreach = $this->data('outreach.json');
        if (OutreachLog::query()->count() === 0) {
            foreach ($outreach as $o) {
                OutreachLog::query()->create($o);
            }
            $this->command?->info('Outreach log seeded: '.count($outreach).' entries');
        }
    }

    private function data(string $file): array
    {
        $path = database_path('seeders/data/'.$file);
        try {
            $raw = file_get_contents($path);
            if ($raw === false) {
                return [];
            }

            return json_decode($raw, true) ?? [];
        } catch (Throwable) {
            return [];
        }
    }
}
