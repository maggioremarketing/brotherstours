(()=>{const bar=document.querySelector('.mobile-bar');if(!bar||!('IntersectionObserver' in window))return;
const on=new Set();
const io=new IntersectionObserver(es=>{es.forEach(e=>{e.isIntersecting?on.add(e.target):on.delete(e.target)});bar.classList.toggle('is-off',on.size>0)},{rootMargin:'-35% 0px -35% 0px'});
['tours','contacto','reserva'].forEach(id=>{const el=document.getElementById(id);if(el)io.observe(el)});})();
