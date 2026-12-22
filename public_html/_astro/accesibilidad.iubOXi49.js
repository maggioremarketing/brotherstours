(()=>{const L=(document.documentElement.lang||'es').slice(0,2);
const S={es:'sobre las cookies',en:'about cookies',pt:'sobre os cookies'}[L]||'sobre las cookies';
const norm=t=>t.replace(/\s+/g,' ').trim();
const fix=()=>{document.querySelectorAll('.vid-media[aria-label]').forEach(b=>{const v=norm(b.textContent);const a=b.getAttribute('aria-label');
if(!v||norm(a).toLowerCase().indexOf(v.toLowerCase())>-1)return;b.setAttribute('aria-label',a.split(':')[0]+': '+v)});
document.querySelectorAll('[data-i18n="cookie.more"]').forEach(a=>{const v=norm(a.textContent);const cur=a.getAttribute('aria-label')||'';
if(v&&cur!==v+' '+S)a.setAttribute('aria-label',v+' '+S)})};
let t;const go=()=>{cancelAnimationFrame(t);t=requestAnimationFrame(fix)};
new MutationObserver(go).observe(document.body,{childList:true,subtree:true,characterData:true});fix();addEventListener('load',go)})();
