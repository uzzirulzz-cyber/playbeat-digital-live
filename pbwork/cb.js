var P={"stateOk":false,"expectedState":"5e1d5fd5a1d5d5942194a4321240a780","flowToken":null,"flowError":null};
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
    m.textContent='Saving the token in the panel…';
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
    m.innerHTML=esc(lines.join(' — '));
    d.hidden=false;d.textContent=w.join('\n');
    b.hidden=false;
    setTimeout(function(){location.href='/admin';},6000);
  }catch(e){fail('Unexpected error',String(e&&e.message||e));}
})();
