#!/usr/bin/env python3
"""Add one-click Meta OAuth connect to the playbeat-digital worker bundle.

New routes:
- GET /oauth2/meta/start    -> stores a state handshake in KV, 302-redirects to
  the Meta OAuth dialog requesting ALL required scopes. Uses response_type=code
  when app credentials are available (enables long-lived exchange), otherwise
  response_type=token (implicit; no secret needed).
- GET /oauth2/meta/callback -> validates the handshake, exchanges the code
  (code flow), renders a self-saving page that reads the admin token from
  localStorage and POSTs the access token to /api/admin/meta/token.
"""
import subprocess

SRC = '/home/z/my-project/pbwork/worker.patched.js'
DST = '/home/z/my-project/pbwork/worker.final.js'

data = open(SRC, 'r', encoding='utf-8').read()

route_anchor = '''if (path === "/oauth2/adsense/callback" && method === "GET") {
      return handleAdsenseOAuthCallback(url, env);
    }'''
route_new = route_anchor + '''
    if (path === "/oauth2/meta/start" && method === "GET") {
      return handleMetaOAuthStart(url, env);
    }
    if (path === "/oauth2/meta/callback" && method === "GET") {
      return handleMetaOAuthCallback(url, env);
    }'''

fn_anchor = 'async function sha256Hex(value) {'
fns = '''var META_OAUTH_KEY = "pb:meta:oauth:v1";
var META_OAUTH_SCOPES_DEFAULT = "pages_show_list,pages_read_engagement,pages_manage_metadata,pages_messaging,instagram_basic,instagram_manage_messages,whatsapp_business_messaging,whatsapp_business_management,ads_management";
var META_OAUTH_APP_ID_FALLBACK = "2326310381542786";
var META_OAUTH_REDIRECT_URI = "https://playbeat.digital/oauth2/meta/callback";
async function handleMetaOAuthStart(url, env) {
  const scopes = url.searchParams.get("scopes") || META_OAUTH_SCOPES_DEFAULT;
  const state = [...crypto.getRandomValues(new Uint8Array(16))].map((b) => b.toString(16).padStart(2, "0")).join("");
  try {
    await env.PLAYBEAT_KV.put(META_OAUTH_KEY, JSON.stringify({ state, at: Date.now() }));
  } catch {
  }
  const appCreds = await metaAppCredentials(env);
  const responseType = appCreds ? "code" : "token";
  const appId = appCreds && appCreds.appId || META_OAUTH_APP_ID_FALLBACK;
  const params = new URLSearchParams({
    client_id: appId,
    redirect_uri: META_OAUTH_REDIRECT_URI,
    state,
    response_type: responseType,
    scope: scopes,
    auth_type: "rerequest"
  });
  return Response.redirect(`https://www.facebook.com/v23.0/dialog/oauth?${params.toString()}`, 302);
}
__name(handleMetaOAuthStart, "handleMetaOAuthStart");
async function handleMetaOAuthCallback(url, env) {
  const errorParam = url.searchParams.get("error_description") || url.searchParams.get("error");
  const code = url.searchParams.get("code");
  const state = url.searchParams.get("state");
  let expectedState = null;
  let stateOk = false;
  try {
    const raw = await env.PLAYBEAT_KV.get(META_OAUTH_KEY);
    if (raw) {
      const rec = JSON.parse(raw);
      if (rec && rec.state && Date.now() - rec.at < 15 * 60 * 1e3) {
        expectedState = rec.state;
        stateOk = state === rec.state;
        if (stateOk) {
          await env.PLAYBEAT_KV.delete(META_OAUTH_KEY);
        }
      }
    }
  } catch {
  }
  let flowToken = null;
  let flowError = errorParam || null;
  if (!flowError && code) {
    const appCreds = await metaAppCredentials(env);
    if (!appCreds) {
      flowError = "Code exchange needs the Meta App ID + App Secret. Save them in the admin panel (Meta Platform card), then reconnect.";
    } else {
      try {
        const res = await fetch(
          `https://graph.facebook.com/v23.0/oauth/access_token?${new URLSearchParams({
            client_id: appCreds.appId,
            client_secret: appCreds.appSecret,
            redirect_uri: META_OAUTH_REDIRECT_URI,
            code
          }).toString()}`
        );
        const data = await res.json().catch(() => ({}));
        if (!res.ok || !data.access_token) {
          throw new Error(data.error && data.error.message || `Graph API error ${res.status}`);
        }
        flowToken = String(data.access_token);
      } catch (err) {
        flowError = err.message;
      }
    }
  }
  return metaCallbackHtml(stateOk, expectedState, flowToken, flowError);
}
__name(handleMetaOAuthCallback, "handleMetaOAuthCallback");
function metaCallbackHtml(stateOk, expectedState, flowToken, flowError) {
  const payload = JSON.stringify({ stateOk, expectedState, flowToken, flowError });
  return new Response(
    `<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Meta connect \\xB7 Playbeat Digital</title><style>body{font-family:system-ui,sans-serif;background:#0f1216;color:#e3e8f2;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0}div{max-width:640px;padding:32px;background:#171b22;border-radius:12px;border:1px solid #2a3140}h1{margin:0 0 8px;font-size:22px}p{margin:6px 0;line-height:1.5;color:#b9c2d4}code{background:#0f1216;padding:2px 6px;border-radius:4px;font-size:13px}button{margin-top:16px;background:#5f76e8;color:#fff;border:0;border-radius:8px;padding:10px 18px;font-size:14px;cursor:pointer}pre{white-space:pre-wrap;background:#0f1216;padding:10px;border-radius:8px;font-size:12px;color:#9fd6a0}</style></head><body><div><h1 id="t">Connecting Meta\\u2026</h1><p id="m">Validating the handshake and saving the token.</p><pre id="d" hidden></pre><button id="b" hidden onclick="location.href='/admin'">Open admin panel</button></div><script>var P=${payload};
(async function(){
  var t=document.getElementById('t'),m=document.getElementById('m'),d=document.getElementById('d'),b=document.getElementById('b');
  function fail(title,msg){t.textContent=title;m.textContent=msg;b.hidden=false;}
  function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
  try{
    var token=P.flowToken||null,err=P.flowError||null;
    if(!token&&!err){
      var h=new URLSearchParams((location.hash||'').replace(/^#/,''));
      var fragTok=h.get('access_token');
      var fragErr=h.get('error_description')||h.get('error')||null;
      var fragState=h.get('state');
      if(fragErr){err=fragErr;}
      else if(!P.stateOk&&(!fragState||!P.expectedState||fragState!==P.expectedState)){err='Invalid or expired connect link. Start the connection again.';}
      else if(fragTok){token=fragTok;}
      else{err='No access token was returned by Meta.';}
    }
    if(err){fail('Meta connect failed',err);return;}
    var admin=localStorage.getItem('pb_admin_token_v1');
    if(!admin){fail('Admin sign-in required','Open the admin panel first and sign in, then run this connect link again.');return;}
    m.textContent='Saving the token in the panel\\u2026';
    var res=await fetch('/api/admin/meta/token',{method:'POST',headers:{'Content-Type':'application/json','Authorization':'Bearer '+admin},body:JSON.stringify({token:token})});
    var data=await res.json().catch(function(){return{};});
    if(!data.ok){fail('Could not save the token',data.error||('HTTP '+res.status));return;}
    var r=data.record||data;
    t.textContent='Meta connected';
    var lines=[];
    if(r.userName)lines.push('Identity: '+r.userName);
    if(r.appId)lines.push('App: '+r.appId);
    if(r.kind)lines.push('Token: '+r.kind+(r.expiresAt?(' (expires '+new Date(r.expiresAt).toLocaleString()+')'):''));
    if(r.scopes&&r.scopes.length)lines.push('Scopes: '+r.scopes.join(', '));
    var w=data.warnings||[];
    if(!w.length&&r.warnings)w=r.warnings;
    m.innerHTML=esc(lines.join(' \\u2014 '));
    d.hidden=false;d.textContent=w.join('\\\\n');
    b.hidden=false;
    setTimeout(function(){location.href='/admin';},6000);
  }catch(e){fail('Unexpected error',String(e&&e.message||e));}
})();
</script></body></html>`,
    { headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store" } }
  );
}
__name(metaCallbackHtml, "metaCallbackHtml");
''' + fn_anchor

count1 = data.count(route_anchor)
count2 = data.count(fn_anchor)
print('route anchor:', count1, '| fn anchor:', count2)
if count1 != 1 or count2 != 1:
    raise SystemExit('anchor mismatch — aborting')

data = data.replace(route_anchor, route_new)
data = data.replace(fn_anchor, fns)
open(DST, 'w', encoding='utf-8').write(data)
print('wrote', DST, len(data), 'bytes')

r = subprocess.run(['node', '--check', DST], capture_output=True, text=True)
print('node --check:', 'OK' if r.returncode == 0 else r.stderr[:800])
