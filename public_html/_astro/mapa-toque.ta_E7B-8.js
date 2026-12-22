(()=>{const s=document.getElementById('mapSvg');if(!s)return;
const fit=()=>{const pins=[...s.querySelectorAll('.pin')];const hs=pins.map(p=>p.querySelector('.hit'));
const c=hs.map(h=>{if(!h)return null;const b=h.getBoundingClientRect();return{h,x:b.x+b.width/2,y:b.y+b.height/2,w:b.width/2,r:+h.dataset.r0||+h.getAttribute('r')}});
c.forEach(o=>{if(o&&!o.h.dataset.r0)o.h.dataset.r0=o.r});
c.forEach(o=>{if(!o||!o.w)return;let d=1e9;c.forEach(q=>{if(q&&q!==o)d=Math.min(d,Math.hypot(q.x-o.x,q.y-o.y))});
const want=Math.min(22,d/2);const k=o.r/o.w;o.h.setAttribute('r',Math.max(o.r,want*k).toFixed(2));o.h.style.pointerEvents='all'})};
let t;const go=()=>{cancelAnimationFrame(t);t=requestAnimationFrame(fit)};
new MutationObserver(go).observe(s,{childList:true});addEventListener('resize',go);go();setTimeout(go,600)})();
