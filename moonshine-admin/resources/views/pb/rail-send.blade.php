<form method="POST" action="{{ $postUrl }}" style="display:flex;gap:12px;flex-wrap:wrap;align-items:flex-end;margin:12px 0;">
    @csrf
    <div style="flex:0 1 220px;">
        <label style="display:block;font-size:13px;opacity:.8;margin-bottom:6px;">To (full phone number)</label>
        <input type="text" name="to" required placeholder="9665XXXXXXXX"
            style="width:100%;padding:10px 14px;border-radius:10px;font-size:14px;background:var(--bg-secondary,#1c2536);color:var(--primary,#fff);border:1px solid var(--border-color,#314158);">
    </div>
    <div style="flex:1 1 420px;">
        <label style="display:block;font-size:13px;opacity:.8;margin-bottom:6px;">Message (owner-approved content only)</label>
        <textarea name="text" required rows="3" placeholder="Approved message text…"
            style="width:100%;padding:10px 14px;border-radius:10px;font-size:14px;background:var(--bg-secondary,#1c2536);color:var(--primary,#fff);border:1px solid var(--border-color,#314158);"></textarea>
    </div>
    <button type="submit" style="padding:10px 20px;border-radius:10px;border:none;cursor:pointer;font-weight:600;background:var(--success,#31c48d);color:#04291d;">
        Send via rail
    </button>
</form>
