#!/usr/bin/env python3
"""Patch the deployed playbeat-digital worker bundle:
- WhatsApp status handler: add third fallback probing waPhoneNumberId directly
  (works with tokens that have whatsapp_business_messaging even when the
  /me/whatsapp_business_accounts edge is unavailable for user tokens).
- Meta overview handler: same fallback so the panel flips WhatsApp to
  connected once a Phone Number ID is configured.
"""
import sys

SRC = '/home/z/my-project/pbwork/worker.js'
DST = '/home/z/my-project/pbwork/worker.patched.js'

data = open(SRC, 'r', encoding='utf-8').read()

# ---------------------------------------------------------------------------
# Patch A: /api/admin/meta/whatsapp status handler
# Insert before the final `return json({` of that handler.
anchor_a = '''        return json({
          ok: true,
          connected: !!waba,
          waba,
          source,'''
patch_a = '''        if (!waba && metaCfg.waPhoneNumberId) {
          try {
            const phone = await graphGet(
              `/${metaCfg.waPhoneNumberId}`,
              { fields: "id,display_phone_number,verified_name,quality_rating" },
              waToken
            );
            if (phone && phone.id) {
              waba = {
                id: phone.account_id || metaCfg.waPhoneNumberId,
                name: phone.verified_name || "WhatsApp Business Phone",
                phoneNumbers: [phone],
                templates: []
              };
              source = "phone-number";
              error = null;
            }
          } catch (err) {
            error = err.message;
          }
        }
''' + anchor_a

# ---------------------------------------------------------------------------
# Patch B: /api/admin/meta/overview handler — after the wabaId direct check.
anchor_b = '''          if (!overview.whatsapp.connected) {
            const metaCfg = await metaConfigFor(env);
            if (metaCfg.wabaId) {
              const direct = await graphGet(`/${metaCfg.wabaId}`, { fields: "id,name" }, waToken).catch(() => null);
              overview.whatsapp.connected = !!direct;
            }
          }'''
patch_b = '''          if (!overview.whatsapp.connected) {
            const metaCfg = await metaConfigFor(env);
            if (metaCfg.wabaId) {
              const direct = await graphGet(`/${metaCfg.wabaId}`, { fields: "id,name" }, waToken).catch(() => null);
              overview.whatsapp.connected = !!direct;
            }
            if (!overview.whatsapp.connected && metaCfg.waPhoneNumberId) {
              const directPhone = await graphGet(
                `/${metaCfg.waPhoneNumberId}`,
                { fields: "id,display_phone_number,verified_name" },
                waToken
              ).catch(() => null);
              if (directPhone && directPhone.id) {
                overview.whatsapp.connected = true;
                overview.whatsapp.viaPhoneId = true;
              }
            }
          }'''

count_a = data.count(anchor_a)
count_b = data.count(anchor_b)
print(f'anchor A occurrences: {count_a}')
print(f'anchor B occurrences: {count_b}')
if count_a != 2 or count_b != 1:
    # anchor A appears twice (worker code + embedded SPA copy); both must be
    # patched so the embedded admin source stays in sync.
    if count_a not in (1, 2) or count_b not in (1, 2):
        print('UNEXPECTED anchor counts — aborting for manual review')
        sys.exit(1)

data = data.replace(anchor_a, patch_a)
data = data.replace(anchor_b, patch_b)

open(DST, 'w', encoding='utf-8').write(data)
print(f'wrote {DST} ({len(data)} bytes)')

# sanity: syntax check with node
import subprocess
r = subprocess.run(['node', '--check', DST], capture_output=True, text=True)
print('node --check:', 'OK' if r.returncode == 0 else r.stderr[:500])
