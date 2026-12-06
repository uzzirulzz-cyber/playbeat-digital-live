<?php

declare(strict_types=1);

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

/**
 * PlayBeat CRM lead — mirrors download/playbeat-sales-crm.csv.
 *
 * @property string $lead_id
 * @property string $business_name
 * @property string|null $industry
 * @property string|null $country
 * @property string|null $website
 * @property string|null $contact_channel
 * @property string|null $decision_maker
 * @property string|null $product_of_interest
 * @property int $score
 * @property string $status
 * @property string|null $last_contacted
 * @property string|null $next_follow_up
 * @property int $expected_value_usd
 * @property string|null $notes
 */
class Lead extends Model
{
    protected $table = 'leads';

    protected $fillable = [
        'lead_id', 'business_name', 'industry', 'country', 'website',
        'contact_channel', 'decision_maker', 'product_of_interest', 'score',
        'status', 'last_contacted', 'next_follow_up', 'expected_value_usd', 'notes',
    ];

    protected $casts = [
        'score' => 'integer',
        'expected_value_usd' => 'integer',
        'last_contacted' => 'date:Y-m-d',
        'next_follow_up' => 'date:Y-m-d',
    ];

    public const STAGES = ['Researched', 'Contacted', 'Qualified', 'Interested', 'Demo scheduled', 'Proposal submitted', 'Negotiation', 'Payment pending', 'Payment confirmed', 'Delivery in progress', 'Delivered', 'Completed'];
}
