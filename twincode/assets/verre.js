// lumière au survol : position du curseur dans le bouton (hors aperçu de l'atelier et pastilles colorées)
document.addEventListener('pointermove',e=>{const b=e.target.closest&&e.target.closest('button,.lg-btn,[role=tab]');if(!b||b.closest('.pv'))return;
 if(!('lit' in b.dataset))b.dataset.lit=getComputedStyle(b).backgroundImage==='none'?'1':'0';
 const r=b.getBoundingClientRect();b.style.setProperty('--mx',(e.clientX-r.left)+'px');b.style.setProperty('--my',(e.clientY-r.top)+'px')},{passive:true});
