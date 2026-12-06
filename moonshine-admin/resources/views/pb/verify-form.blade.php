<form method="POST" action="{{ $postUrl }}" style="display:flex;gap:12px;flex-wrap:wrap;align-items:flex-end;margin:12px 0;">
    @csrf
    <div style="flex:1 1 420px;">
        <label style="display:block;font-size:13px;opacity:.8;margin-bottom:6px;">TRON transaction hash (64 hex chars)</label>
        <input type="text" name="txid" required placeholder="e.g. 461034344fd15732fa1da5312e884b3b81f6cb5bc82bc4c5a49049bfc2f5985d"
            style="width:100%;padding:10px 14px;border-radius:10px;font-family:ui-monospace,monospace;font-size:14px;background:var(--bg-secondary,#1c2536);color:var(--primary,#fff);border:1px solid var(--border-color,#314158);">
    </div>
    <button type="submit" style="padding:10px 20px;border-radius:10px;border:none;cursor:pointer;font-weight:600;background:var(--primary,#5e72e4);color:var(--white,#fff);">
        Verify on-chain
    </button>
</form>
