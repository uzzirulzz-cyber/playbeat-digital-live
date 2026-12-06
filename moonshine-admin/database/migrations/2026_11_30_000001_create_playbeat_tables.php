<?php

declare(strict_types=1);

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('leads', static function (Blueprint $table): void {
            $table->id();
            $table->string('lead_id')->unique();
            $table->string('business_name');
            $table->string('industry')->nullable();
            $table->string('country')->nullable();
            $table->string('website')->nullable();
            $table->text('contact_channel')->nullable();
            $table->string('decision_maker')->nullable();
            $table->string('product_of_interest')->nullable();
            $table->unsignedTinyInteger('score')->default(0);
            $table->string('status')->default('Researched')->index();
            $table->date('last_contacted')->nullable();
            $table->date('next_follow_up')->nullable()->index();
            $table->unsignedInteger('expected_value_usd')->default(0);
            $table->text('notes')->nullable();
            $table->timestamps();
        });

        Schema::create('invoices', static function (Blueprint $table): void {
            $table->id();
            $table->string('reference')->unique();
            $table->string('lead_id')->nullable()->index();
            $table->string('company')->nullable();
            $table->string('sku')->nullable();
            $table->string('tier')->nullable();
            $table->decimal('amount_usd', 12, 2);
            $table->date('issued_at')->nullable();
            $table->string('status')->default('offered')->index();
            $table->string('sent_to')->nullable();
            $table->string('quotation_message_id')->nullable();
            $table->string('tx_hash')->nullable();
            $table->unsignedInteger('confirmations')->nullable();
            $table->timestamp('verified_at')->nullable();
            $table->timestamps();
        });

        Schema::create('outreach_logs', static function (Blueprint $table): void {
            $table->id();
            $table->date('sent_at')->nullable();
            $table->string('lead_id')->nullable()->index();
            $table->string('lead_name')->nullable();
            $table->string('recipient')->nullable();
            $table->string('kind')->nullable();
            $table->string('result')->nullable();
            $table->string('message_id')->nullable();
            $table->text('summary')->nullable();
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('leads');
        Schema::dropIfExists('invoices');
        Schema::dropIfExists('outreach_logs');
    }
};
