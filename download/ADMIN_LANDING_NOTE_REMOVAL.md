# Hide the security note from the admin landing page (admin.playbeat.digital)

**What you asked:** remove these two lines from the landing page:

> Bearer tokens are verified server-side and kept in memory only for the active
> browser session.
>
> For production deployments, configure `ADMIN_PASSWORD` in Settings → Secrets.

**Where it lives:** the admin console login card footer, served at
https://admin.playbeat.digital (also manage.playbeat.digital).

## Why I could not change it directly tonight

- The console source is in the **private** repo `uzzirulzz-cyber/admin3.0`
  (branch `main`, deployed commit `59d1945`, worker `playbeat-admin`).
- The GitHub PAT used in earlier sessions is no longer stored here (it was
  exposed in chat and recommended for revocation), and the Cloudflare API token
  on file returns "Invalid API Token" — so neither the repo nor the worker can
  be updated from this session until you provide a fresh token.

## Exact block to delete (reconstructed from the live bundle)

In the admin3.0 workspace, open the login view component (search for
`Bearer tokens are verified`) and delete this whole `<div>` block:

```jsx
<div className="mt-4 pt-4 border-t border-[#78a0ff]/20 text-[12.5px] text-[#8fa0c0] leading-relaxed space-y-2">
  <p>
    Bearer tokens are verified server-side and kept in memory only for the
    active browser session.
  </p>
  <p>
    For production deployments, configure{" "}
    <code className="font-mono text-[#dbe5f5] bg-[#78a0ff]/12 px-1.5 py-0.5 rounded-[5px]">
      ADMIN_PASSWORD
    </code>{" "}
    in Settings → Secrets.
  </p>
</div>
```

It sits directly below the status line at the bottom of the sign-in card
(after `{error && ...}` / `{info && ...}`), just before the card's closing
tags. The card keeps its brand footer ("PlayBeat Digital · playbeat.digital").

Then rebuild and redeploy the `playbeat-admin` worker (same command you used
for the 2026-11-26 deploy). Nothing else in the page changes; login, KV
bindings and service bindings are untouched.

## One-liner alternative (if you prefer searching)

- Search the project for: `Bearer tokens are verified`
- Delete the enclosing `<div className="mt-4 pt-4 border-t border-[#78a0ff]/20 ...">` block.
- Rebuild + redeploy.

## What this session DID complete in the meantime

- New homepage "Business Solutions" services section built for the izoko
  storefront (committed locally in `izoko-work/`, ready to push).
- Deployment-affecting credentials needed: a fresh GitHub PAT (repo scope for
  `izoko` and `admin3.0`) — and, if you want the worker redeployed from here,
  a valid Cloudflare API token with Workers Scripts:Edit.
