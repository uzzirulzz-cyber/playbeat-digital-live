<form method="POST" action="{{ $postUrl }}" style="display:flex;gap:12px;flex-wrap:wrap;align-items:flex-end;margin:12px 0;">
    @csrf
    <div style="flex:1 1 320px;">
        <label style="display:block;font-size:13px;opacity:.8;margin-bottom:6px;">Worker admin password (exchanged for a 12h session token — token stays server-side, never displayed)</label>
        <input type="password" name="password" required autocomplete="current-password"
            style="width:100%;padding:10px 14px;border-radius:10px;font-size:14px;background:var(--bg-secondary,#1c2536);color:var(--primary,#fff);border:1px solid var(--border-color,#314158);">
    </div>
    <button type="submit" style="padding:10px 20px;border-radius:10px;border:none;cursor:pointer;font-weight:600;background:var(--primary,#5e72e4);color:var(--white,#fff);">
        Connect rail
    </button>
</form>
