(()=>{const m=new Map();
const scan=()=>document.querySelectorAll('a.tour-open[data-open]').forEach(a=>m.set(a.dataset.open,a.getAttribute('href')));
scan();const g=document.getElementById('tourGrid');if(g)new MutationObserver(scan).observe(g,{childList:true,subtree:true});
document.addEventListener('click',e=>{if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||e.button)return;
const t=e.target.closest('[data-open]');if(!t)return;scan();
const h=t.tagName==='A'?t.getAttribute('href'):null;const u=h&&h.charAt(0)!=='#'?h:m.get(t.dataset.open);
if(!u)return;e.preventDefault();e.stopImmediatePropagation();location.href=u;},true);})();
