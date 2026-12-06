#!/usr/bin/env python3
"""Classify extracted ElectronicFirst products into the requested 4-group taxonomy.

Groups & subcategories (user-specified):
  Gaming:             Game Keys*, Game Skins, Game Top Up & Gift Cards, Game Coins,
                      Game Items, Game Boosting, Game Accounts
  Software & Apps:    Software & OS Keys*, Security & VPN*, AI & Tools, eBooks,
                      Live Streaming & Social, Video & Music, Others
  Retail:             eCommerce, Dining & Food, Travel & Transport, Education,
                      Fashion, Others
  Payment Cards:      eWallet & Prepaid
(*) base buckets added for standard CD keys / OS keys / security software.

Ordering rationale:
  Amazon/payment brands beat generic "gift card" keywords;
  media/social brands (Spotify, Discord...) beat generic "gift card" AND "account"
  (their trials say "only for new accounts");
  gaming gift cards beat OS keys ("Game Pass ... Windows 10 CD Key");
  Minecoins beat Minecraft; platform fallback is last.
"""
import json, re

FULL = '/home/z/my-project/data/ef-products-full.json'

GAMING = 'Gaming'
SOFTWARE = 'Software & Apps'
RETAIL = 'Retail'
PAYMENT = 'Payment Cards'

def rx(pattern):
    return re.compile(pattern, re.I)

RULES = [
    # 0. EF's own storewide prepaid card -> Payment Cards.
    (PAYMENT, 'eWallet & Prepaid', rx(r'^ef gift card|ef gift card \(')),

    # 1. Retail marketplaces (Amazon cards are Retail, not gaming top-ups).
    (RETAIL, 'eCommerce', rx(
        r'amazon|ebay|aliexpress|\betsy\b|sephora|zalando|shopee|lazada|allegro|douglas|notino')),

    # 2. Payment brands before generic gift cards (Google Play/iTunes gift cards).
    (PAYMENT, 'eWallet & Prepaid', rx(
        r'paysafecard|paysafe|\bpaypal\b|\brevolut\b|\bskrill\b|neteller|google play|google gift|'
        r'\bitunes\b|app store|apple gift|apple id|jeton|astropay|flexepin|cashtocode|neosurf|'
        r'ecopayz|muchbetter|prepaid visa|prepaid mastercard|virtual visa|virtual mastercard')),

    # 3. Software & Apps: brand-level rules (before generic gift card / account rules,
    #    so "Spotify Gift Card 12 Month" and "Discord Nitro trial (new accounts)" land here).
    (SOFTWARE, 'AI & Tools', rx(
        r'chatgpt|openai|midjourney|copilot|grammarly|\bcanva\b|perplexity|\bclaude\b|gemini advanced|'
        r'adobe|photoshop|illustrator|premiere pro|acrobat|\bpdf\b|wondershare|filmora|\biobit\b|'
        r'driver booster|advanced systemcare|ccleaner|winrar|winzip|ashampoo|nitro pdf|pdf pro|'
        r'ai tool|ai assistant|ai writer|ai image|\bseo\b|email finder|microsoft designer|'
        r'microsoft 365 copilot|ai writing')),
    (SOFTWARE, 'Security & VPN', rx(
        r'\bvpn\b|antivirus|anti-virus|kaspersky|bitdefender|norton|mcafee|avast|\bavg\b|eset|'
        r'malwarebytes|totalav|surfshark|nordvpn|expressvpn|internet security|password manager|'
        r'home security|identity protection|web protection')),
    (SOFTWARE, 'Video & Music', rx(
        r'spotify|youtube (premium|music|tv)|youtube gift|\bnetflix\b|apple music|'
        r'tidal (premium|hifi|music)|hbo max|\bcrunchyroll\b|deezer|soundcloud|prime video|'
        r'disney\+|paramount\+|peacock tv|hulu|\bdazn\b|eurosport|nba league pass|vk video|'
        r'music streaming|streaming service|streaming subscription')),
    (SOFTWARE, 'Live Streaming & Social', rx(
        r'discord|twitch|telegram|whatsapp|signal premium|snapchat|tiktok|instagram|facebook|'
        r'reddit premium|live streaming|streamlabs|\bx premium\b|\bzoom\b|webex|\bslack\b')),
    (SOFTWARE, 'eBooks', rx(
        r'\be-?books?\b|audiobook|\bkindle\b')),

    # 4. Gaming gift cards / wallet top-ups / membership passes.
    (GAMING, 'Game Top Up & Gift Cards', rx(
        r'gift ?card|gift code|giftcode|gift voucher|psn card|playstation network|e-?shop|'
        r'wallet (code|card|funds|gift|top)|top.?up|topup|pre.?paid|prepaid|'
        r'game pass|ps plus|playstation plus|switch online|xbox live gold|\bea play\b|\bps now\b|'
        r'subscription card|membership card|creator code|steam wallet|xbox gift|steam gift|'
        r'nintendo eshop|nintendo gift|fortnite crew')),

    # 5. In-game currencies (before Minecraft rule so Minecoins stay coins).
    (GAMING, 'Game Coins', rx(
        r'minecoins|v-?bucks|apex coins|cod points|fifa points|fc points|robux|roblox|'
        r'\bcoins\b|helix credits|valorant points|war bonds|unknown cash|\bap cash\b|'
        r'cash card|steam points|in-?game currency|currency pack|gems pack|diamonds pack|'
        r'free fire \d|gold pack|shark cash')),

    # 6. Minecraft full games (before OS keys: "... PC Windows 10 CD Key" is a game).
    (GAMING, 'Game Keys', rx(
        r'minecraft: java|java & bedrock|bedrock edition|minecraft dungeons|minecraft legends|'
        r'minecraft starter')),

    # 7. Cosmetics.
    (GAMING, 'Game Skins', rx(
        r'\bskins?\b|operator skin|\boutfit\b|cosmetic|\bcamo\b|weapon charm|\bemblem\b|\bwrap\b')),

    # 8. Boosting / XP.
    (GAMING, 'Game Boosting', rx(
        r'\bboost\b|double xp|boosting|powerlevel|leveling|xp farm|\bcarry\b')),

    # 9. Software & OS / Microsoft productivity.
    (SOFTWARE, 'Software & OS Keys', rx(
        r'windows (?:\d|xp|vista) (?:\d\d|professional|pro\b|home|enterprise|education|\bn\b|oem|retail)|'
        r'windows xp|windows vista|\boffice\b|microsoft 365|\boem key\b|'
        r'retail key|telephone activation|software bundle|office suite|\boutlook\b|'
        r'windows server|sql server|visual studio|\bvisio\b|project pro|project professional|'
        r'microsoft project|power bi')),

    # 10. Gaming accounts (after brand rules so trials "for new accounts" stay put).
    (GAMING, 'Game Accounts', rx(
        r'pre-?loaded|preloaded|\baccount\b|trial only|existing players|new accounts? only|'
        r'ready-?made|fresh account|leveled account')),

    # 11. DLC / content packs.
    (GAMING, 'Game Items', rx(
        r'\bdlc\b|expansion|season pass|\bupgrade\b|\bbonus\b|add-?on|\bitems?\b|\bpack\b|'
        r'founder|\belite\b|\bvip\b|battle pass|content token|deluxe content|preorder bonus|'
        r'pre-order bonus|\bbundle\b|starter pack')),
]

GAMING_SRC_CATS = {
    'pc-games', 'cdkeys', 'steam-pc-games-preloaded', 'xbox', 'xbox-one-console-games',
    'nintendo-switch-games', 'fortnite', 'pre-order', 'november-deals', 'best-sellers',
    'trending-deals', 'fm27-deals', 'mw4-deals', 'xbox-game-pass', 'xbox-live-gold-memberships',
    'playstation', 'nintendo-eshop-codes-us', 'nintendo-eshop-codes-eu-uk',
}

def classify(name, platform, src_cats):
    text = name
    for group, sub, r in RULES:
        if r.search(text):
            return group, sub
    plat = (platform or '').lower()
    src = set(src_cats or [])
    is_gaming_src = bool(src & GAMING_SRC_CATS)
    if plat in ('steam', 'xbox', 'playstation', 'nintendo') or (plat == 'pc' and is_gaming_src):
        return GAMING, 'Game Keys'
    if plat == 'windows / office':
        # A game CD key can mention "Windows 10" in its title — trust the source
        # category first, only real software/office source categories become OS keys.
        if is_gaming_src:
            return GAMING, 'Game Keys'
        return SOFTWARE, 'Software & OS Keys'
    if plat == 'multi-device':
        return SOFTWARE, 'Others'
    return RETAIL, 'Others'

def main():
    d = json.load(open(FULL))
    products = d['products']
    counts = {}
    for p in products:
        group, sub = classify(p['name'], p.get('platform'), p.get('sourceCategories'))
        p['group'] = group
        p['subcategory'] = sub
        counts.setdefault(group, {}).setdefault(sub, 0)
        counts[group][sub] += 1
    d['meta']['taxonomy'] = {
        'Gaming': ['Game Keys', 'Game Skins', 'Game Top Up & Gift Cards', 'Game Coins', 'Game Items', 'Game Boosting', 'Game Accounts'],
        'Software & Apps': ['Software & OS Keys', 'Security & VPN', 'AI & Tools', 'eBooks', 'Live Streaming & Social', 'Video & Music', 'Others'],
        'Retail': ['eCommerce', 'Dining & Food', 'Travel & Transport', 'Education', 'Fashion', 'Others'],
        'Payment Cards': ['eWallet & Prepaid'],
    }
    json.dump(d, open(FULL, 'w'), indent=1)
    print(json.dumps(counts, indent=1))
    print('total:', len(products))

if __name__ == '__main__':
    main()
