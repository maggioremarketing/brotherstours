(()=>{const svg=document.getElementById('mapSvg');if(!svg)return;
const es=document.documentElement.lang.indexOf('en')===0?',':'.';
const W={es:'Altitud',en:'Elevation',pt:'Altitude'}[document.documentElement.lang.slice(0,2)]||'Altitud';
const A={'Papudo':'0 m','Valparaíso':'0–300 m','Casablanca':'≈ 250 m','Santiago':'570 m','Farellones':'2.400–2.700 m','Portillo':'2.880 m','El Yeso':'≈ 2.500 m','Termas de Colina':'≈ 2.500 m'};
const run=()=>{svg.querySelectorAll('.pin').forEach(p=>{const l=p.querySelector('.lbl');const a=A[p.dataset.place];if(!l||!a||p.querySelector('.lbl-alt'))return;
const t=document.createElementNS('http://www.w3.org/2000/svg','text');t.setAttribute('class','lbl-alt');t.setAttribute('x',l.getAttribute('x'));
t.setAttribute('y',parseFloat(l.getAttribute('y'))+(p.dataset.place==='Farellones'?-15:15));t.setAttribute('text-anchor',l.getAttribute('text-anchor')||'start');
t.textContent=es===','?a.replace(/\./g,','):a;p.appendChild(t);const al=p.getAttribute('aria-label');if(al)p.setAttribute('aria-label',al+'. '+W+': '+t.textContent);});};
run();new MutationObserver(run).observe(svg,{childList:true,subtree:true});})();
