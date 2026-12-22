// --- projets (vue native, cartes ou liste)
let pjPick=false,pjMsg='';const pjChanged=new Set();
let pjView=(()=>{try{return localStorage.getItem('twincode-pjview')||'cartes'}catch(e){return 'cartes'}})(),pjSort='last',pjRev=false,pjQ='',pjLang='';
function langBar(c){const tot=Object.values(c.languages).reduce((a,b)=>a+b,0)||1;const b=el('div','lbar');Object.entries(c.languages).sort((a,b)=>b[1]-a[1]).forEach(([l,n])=>{const i=el('i');i.style.flex=n/tot;i.style.background=LANGC[l]||'#999';i.title=l+' · '+Math.round(100*n/tot)+' %';b.append(i)});return b}
function hbadge(c){const h=health(c);const s=el('span','hb '+(h>=70?'ok':h>=45?'mid':'low'),h+'');s.title='Santé '+h+'/100 : '+c.doc+' % documenté, '+c.long+' fonction'+(c.long>1?'s':'')+' de plus de 50 lignes';return s}
function pjActions(c){const a=el('div','pact');const mk=(t,f)=>{const b=el('button',null,t);b.addEventListener('click',e=>{e.stopPropagation();f()});return b};
 a.append(mk('Circuit',()=>{show('circuits');$('circ').value=c.name;loadCircuit()}),mk('Améliorations',()=>{show('ameliorations');$('ip').value=c.name;imps()}));
 if(api&&(D.hub||[]).some(h=>h.name===c.name)){const o=mk('Retirer de l\'index',()=>pjSave({[c.name]:true}));o.className='out';o.title='Garde le projet dans ta liste, mais hors de la recherche, du graphe et de ce que Claude peut lire';a.append(o)}
 if(c.url&&/^https:\/\//.test(c.url)){const l=el('a',null,'GitHub ↗');l.href=c.url;l.target='_blank';l.rel='noopener';a.append(l)}return a}
function projets(){const w=$('projets');w.replaceChildren();const C=D.cards;
 const head=el('div','hello');const l=el('div');l.append(el('h1',null,'Mes projets'),el('p',null,C.length+' projets · '+fmt(C.reduce((a,c)=>a+c.methods,0))+' méthodes · '+fmt(C.reduce((a,c)=>a+c.lines,0))+' lignes'));
 const tools=el('div','qa');const q=el('input');q.type='search';q.placeholder='Filtrer : nom, techno…';q.value=pjQ;q.setAttribute('aria-label','Filtrer les projets');
 const so=el('select');so.setAttribute('aria-label','Trier');[['last','Activité récente'],['methods','Taille'],['health','Santé (fragiles d\'abord)'],['cross','Liens avec les autres'],['name','Nom']].forEach(([k,t])=>so.append(new Option(t,k)));so.value=pjSort;
 const seg=el('div','seg');seg.setAttribute('role','group');seg.setAttribute('aria-label','Affichage');[['cartes','Cartes'],['liste','Liste']].forEach(([k,t])=>{const b=el('button',null,t);b.setAttribute('aria-pressed',pjView===k);b.addEventListener('click',()=>{pjView=k;try{localStorage.setItem('twincode-pjview',k)}catch(e){}projets()});seg.append(b)});
 const pk=el('button','pbtn',pjPick?'Fermer le choix':'Choisir les projets');pk.setAttribute('aria-expanded',pjPick);pk.addEventListener('click',()=>{pjPick=!pjPick;projets()});
 tools.append(q,so,seg,pk);head.append(l,tools);w.append(head);pjBanner(w);if(pjPick)pjPicker(w);
 const langs=[...new Set(C.flatMap(c=>Object.keys(c.languages)))];const chips=el('div','lchips');[['','Tous']].concat(langs.map(x=>[x,x])).forEach(([k,t])=>{const b=el('button',null);if(k){const d=el('i','dotlang');d.style.background=LANGC[k]||'#999';b.append(d)}b.append(document.createTextNode(t));b.setAttribute('aria-pressed',pjLang===k);b.addEventListener('click',()=>{pjLang=k;projets()});chips.append(b)});w.append(chips);
 const box=el('div',pjView==='cartes'?'pgrid':'plist');w.append(box);
 const render=()=>{box.replaceChildren();const f=pjQ.toLowerCase();let L=C.filter(c=>(!pjLang||c.languages[pjLang])&&(!f||(c.name+' '+c.tags.join(' ')+' '+c.stack.join(' ')+' '+Object.keys(c.languages).join(' ')+' '+c.intro).toLowerCase().includes(f)));
  const key={last:c=>c.last||'',methods:c=>c.methods,health:c=>-health(c),cross:c=>c.cross,name:c=>c.name.toLowerCase()}[pjSort];L.sort((a,b)=>{const x=key(a),y=key(b);return pjSort==='name'?x.localeCompare(y):(x<y?1:x>y?-1:0)});if(pjRev)L.reverse();
  if(!L.length){box.append(el('p','empty','Aucun projet ne correspond. Efface le filtre pour tout revoir.'));return}
  L.forEach((c,i)=>{const lang=Object.keys(c.languages).sort((a,b)=>c.languages[b]-c.languages[a])[0];
   if(pjView==='liste'){const r=el('div','prj');r.dataset.name=c.name;r.style.setProperty('--i',Math.min(i,16));const n=el('div','pn');const d=el('i','dotlang');d.style.background=LANGC[lang]||'#999';n.append(d,el('b',null,c.name));
    r.append(n,el('span','pm',ago(c.last)),el('span','num',fmt(c.methods)+' méth.'),el('span','num',c.doc+' % doc'),hbadge(c),pjActions(c));box.append(r);return}
   const k=el('article','pcard');k.dataset.name=c.name;k.style.setProperty('--i',Math.min(i,16));const top=el('div','ptop');const n=el('h3');const d=el('i','dotlang');d.style.background=LANGC[lang]||'#999';n.append(d,document.createTextNode(c.name));top.append(n,hbadge(c));
   k.append(top,el('p','pm',(c.last?'Actif '+ago(c.last):'Pas d\'historique git')+' · '+fmt(c.files)+' fichiers'));if(c.intro)k.append(el('p','pintro',c.intro));k.append(langBar(c));
   const st=el('div','pstats');[[fmt(c.methods),'méthodes'],[fmt(c.lines),'lignes'],[c.doc+' %','documenté'],[fmt(c.cross),'liens']].forEach(([v,t])=>{const s=el('div');s.append(el('b',null,v),el('span',null,t));st.append(s)});k.append(st);
   const tg=el('div','ptags');[...new Set([...c.stack,...c.tags])].slice(0,6).forEach(t=>tg.append(el('span',null,t)));if(tg.children.length)k.append(tg);
   if(c.hubs&&c.hubs.length)k.append(el('p','phubs','Méthodes clés : '+c.hubs.slice(0,4).join(' · ')));k.append(pjActions(c));box.append(k)});
  enter($('v-projets'))};
 q.addEventListener('input',()=>{pjQ=q.value;render()});so.addEventListener('change',()=>{pjSort=so.value;render()});render()}
// --- entrée animée des blocs à chaque changement d'onglet
function enter(sec){if(!sec||matchMedia('(prefers-reduced-motion: reduce)').matches)return;const els=sec.querySelectorAll('.tile,.panel,.pcard,.prj,.chart,.imp,.res,.bc,.st,.tiles>div,.hello,.lchips');let i=0;els.forEach(e=>{e.style.setProperty('--i',Math.min(i++,18))});sec.classList.remove('enter');void sec.offsetWidth;sec.classList.add('enter')}

// --- choix des projets indexés (écrit dans twincode.toml)
async function pjSave(map){if(!api){pjMsg='Lance « twincode serve » pour modifier la liste.';projets();return}
 try{const r=await fetch('/api/exclude',{method:'POST',headers:{'Content-Type':'application/json','X-TwinCode':'1'},body:JSON.stringify({exclude:map})});const j=await r.json();
  if(!j.ok){pjMsg='Échec : '+(j.error||r.status);projets();return}D.hub=j.hub;Object.keys(map).forEach(n=>pjChanged.add(n));pjMsg=''}catch(e){pjMsg='Le serveur ne répond pas.'}projets()}
function pjPending(){const inIx=new Set(D.cards.map(c=>c.name));return (D.hub||[]).filter(h=>h.exclude?inIx.has(h.name):(!inIx.has(h.name)&&pjChanged.has(h.name)))}
function pjBanner(w){const P=pjPending();if(!P.length&&!pjMsg)return;const b=el('div','pbanner');b.setAttribute('role','status');
 if(pjMsg){b.append(el('span',null,pjMsg));w.append(b);return}
 const out=P.filter(h=>h.exclude).length,back=P.length-out;
 b.append(el('span',null,[out?out+' projet'+(out>1?'s':'')+' à retirer':'',back?back+' à remettre':''].filter(Boolean).join(' · ')+'. Réindexe pour appliquer.'));
 const go=el('button','pbtn go','Réindexer maintenant');go.addEventListener('click',()=>pjReindex(go,b));b.append(go);w.append(b)}
async function pjReindex(go,b){go.disabled=true;go.textContent='Indexation…';const sp=b.querySelector('span');
 try{const r=await fetch('/api/reindex',{method:'POST',headers:{'X-TwinCode':'1'}});const j=await r.json();if(!j.ok&&!/cours/.test(j.error||'')){sp.textContent='Échec : '+j.error;go.disabled=false;go.textContent='Réessayer';return}}catch(e){sp.textContent='Le serveur ne répond pas.';return}
 sp.textContent='Indexation en cours. Avec beaucoup de projets, ça prend quelques minutes.';
 const t=setInterval(async()=>{try{const s=await (await fetch('/api/reindex')).json();if(s.running)return;clearInterval(t);
  if(s.done){location.hash='projets';location.reload()}else{sp.textContent='Échec : '+(s.error||'inconnu');go.disabled=false;go.textContent='Réessayer'}}catch(e){}},2500)}
function pjPicker(w){const H=(D.hub||[]).slice().sort((a,b)=>a.name.localeCompare(b.name));const box=el('div','pj-pick');
 box.append(el('h2',null,'Projets dans l\'index'),el('p','sub','Coché : le projet est cherché, relié et lisible par Claude. Décoché : il reste dans ta liste, mais n\'est plus indexé.'));
 const want=new Map(H.map(h=>[h.name,!h.exclude]));const tl=el('div','ptools');const f=el('input');f.type='search';f.placeholder='Filtrer les projets';f.setAttribute('aria-label','Filtrer les projets');
 const cnt=el('span','sub');const list=el('div','plist2');
 const draw=()=>{list.replaceChildren();const q=f.value.toLowerCase();H.filter(h=>!q||h.name.toLowerCase().includes(q)).forEach(h=>{const lb=el('label');const cb=el('input');cb.type='checkbox';cb.checked=want.get(h.name);lb.classList.toggle('off',!cb.checked);
   cb.addEventListener('change',()=>{want.set(h.name,cb.checked);lb.classList.toggle('off',!cb.checked);count()});const n=el('span',null,h.name);n.title=h.where;lb.append(cb,n);list.append(lb)});count()};
 const count=()=>{const on=[...want.values()].filter(Boolean).length;cnt.textContent=on+' / '+H.length+' indexés'};
 const vis=()=>[...list.querySelectorAll('label span')].map(s=>s.textContent);
 const all=el('button','pbtn','Tout cocher'),none=el('button','pbtn','Tout décocher');all.addEventListener('click',()=>{vis().forEach(n=>want.set(n,true));draw()});none.addEventListener('click',()=>{vis().forEach(n=>want.set(n,false));draw()});
 const save=el('button','pbtn go','Enregistrer');save.disabled=!api;if(!api)save.title='Lance « twincode serve » pour activer';
 save.addEventListener('click',()=>{const m={};H.forEach(h=>{const ex=!want.get(h.name);if(ex!==h.exclude)m[h.name]=ex});if(!Object.keys(m).length){pjPick=false;projets();return}pjPick=false;pjSave(m)});
 f.addEventListener('input',draw);tl.append(f,all,none,cnt,save);box.append(tl,list);w.append(box);draw()}
