#!/bin/bash
# Deploy the playbeat-digital storefront worker + dist assets.
# MUST run with cwd pbwork so wrangler reads pbwork/wrangler.jsonc (NOT the
# root Next.js config whose opennextjs build breaks the deploy).
set -e
cd /home/z/my-project/pbwork
export CLOUDFLARE_API_TOKEN="$(cat /home/z/my-project/scripts/cf_token.txt)"
export CLOUDFLARE_ACCOUNT_ID="$(cat /home/z/my-project/scripts/cf_account_id.txt)"
npx wrangler deploy
