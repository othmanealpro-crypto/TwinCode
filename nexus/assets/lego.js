// --- atelier de styles (briques à glisser, aperçu vivant, consigne pour Claude)
const LG=D.bricks||{cats:[],bricks:[],presets:[]};const BK=Object.fromEntries(LG.bricks.map(b=>[b.id,b]));const CAT=Object.fromEntries(LG.cats.map(c=>[c.key,c]));
let combo=(()=>{try{const c=JSON.parse(localStorage.getItem('nexus-combo'));if(c&&Array.isArray(c.bricks))return {name:c.name||'Mon style',bricks:c.bricks.filter(id=>BK[id])}}catch(e){}return {name:'SaaS sobre',bricks:[...(LG.presets[0]||{bricks:[]}).bricks]}})();
const saveCur=()=>{try{localStorage.setItem('nexus-combo',JSON.stringify(combo))}catch(e){}};
const savedCombos=()=>{try{return JSON.parse(localStorage.getItem('nexus-combos'))||[]}catch(e){return []}};
const ICO={home:'<path d="M3 11 12 4l9 7v9h-6v-6H9v6H3z"/>',chart:'<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',users:'<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0M16 4.5a3.5 3.5 0 0 1 0 7M21.5 20a6 6 0 0 0-4-5.6"/>',gear:'<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1 7 17M17 7l2.1-2.1"/>'};
const ico=k=>'<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+ICO[k]+'</svg>';
let toastT;function toast(t){let e=$('lgtoast');if(!e){e=el('div','lg-toast');e.id='lgtoast';e.setAttribute('role','status');document.body.append(e)}e.textContent=t;e.classList.add('on');clearTimeout(toastT);toastT=setTimeout(()=>e.classList.remove('on'),2200)}
function addBrick(id){const b=BK[id];if(!b)return;if(combo.bricks.includes(id)){toast(b.name+' est déjà dans ton combo');return}
 const c=CAT[b.cat];if(c.single){const old=combo.bricks.find(x=>BK[x].cat===b.cat);if(old){combo.bricks=combo.bricks.filter(x=>x!==old);toast(c.name+' : '+BK[old].name+' → '+b.name)}}
 combo.bricks.push(id);saveCur();lego(true)}
function removeBrick(id){combo.bricks=combo.bricks.filter(x=>x!==id);saveCur();lego(true)}
// contraste WCAG
function lum(h){const v=h.replace('#','').match(/../g).map(x=>parseInt(x,16)/255).map(c=>c<=.03928?c/12.92:Math.pow((c+.055)/1.055,2.4));return .2126*v[0]+.7152*v[1]+.0722*v[2]}
function ratio(a,b){if(!/^#[0-9a-f]{6}$/i.test(a)||!/^#[0-9a-f]{6}$/i.test(b))return 21;const x=lum(a),y=lum(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)}
function warnings(){const W=[],bs=combo.bricks.map(id=>BK[id]),has=id=>combo.bricks.includes(id),v={};bs.forEach(b=>Object.assign(v,b.vars||{}));
 const fx=bs.filter(b=>b.cat==='effets');if(fx.length>2)W.push(fx.length+' effets cumulés : l\'écran risque d\'être chargé. Garde-en un ou deux.');
 if(v['--ink']&&v['--surface']&&ratio(v['--ink'],v['--surface'])<4.5)W.push('Contraste texte/surface de '+ratio(v['--ink'],v['--surface']).toFixed(1)+':1, sous le minimum de 4,5:1.');
 if(v['--accent']&&v['--accent-ink']&&ratio(v['--accent'],v['--accent-ink'])<4.5)W.push('Texte du bouton principal à '+ratio(v['--accent'],v['--accent-ink']).toFixed(1)+':1 sur l\'accent : prévois un texte plus contrasté pour les petits libellés.');
 if(has('c-verre')&&!has('e-aurore')&&!has('e-grille'))W.push('Le verre ne se voit que sur un fond qui vit : ajoute « Aurore » ou une image de fond.');
 if(has('t-pixel')&&has('d-compact'))W.push('Police pixel + densité compacte : les titres vont déborder. Préfère « Normale ».');
 if((has('c-brutal')||has('b-brutal'))&&has('f-galet'))W.push('Le brutal tient mal avec des coins très ronds. Essaie « Doux » ou « Carré ».');
 const miss=LG.cats.filter(c=>c.single&&!bs.some(b=>b.cat===c.key)).map(c=>c.name.toLowerCase());if(miss.length)W.push('Pas encore choisi : '+miss.join(', ')+'. L\'aperçu utilise une valeur neutre.');
 return W}
// aperçu
const SER=[[38,52,45,61,58,72,80],[22,30,34,29,41,44,52]],MON=['lun','mar','mer','jeu','ven','sam','dim'];
function chartSVG(kind){const W=420,H=150,P=18,mx=90,sv2=(t,a,txt)=>{const e=sv(t,a);if(txt)e.textContent=txt;return e};const s=sv('svg',{viewBox:'0 0 '+W+' '+H,role:'img','aria-label':'Graphique d\'exemple'});
 const y=v=>H-P-(v/mx)*(H-2*P),x=i=>P+i*((W-2*P)/6);[0,.5,1].forEach(f=>s.append(sv('line',{x1:P,x2:W-P,y1:y(mx*f),y2:y(mx*f),stroke:'var(--line)','stroke-width':1})));
 if(kind==='donut'){s.innerHTML='';const parts=[42,28,18,12],R=52,C=2*Math.PI*R;let off=0;s.setAttribute('viewBox','0 0 420 150');parts.forEach((p,i)=>{s.append(sv('circle',{cx:90,cy:75,r:R,fill:'none',stroke:'var(--c'+(i+1)+')','stroke-width':18,'stroke-dasharray':(C*p/100-2)+' '+C,'stroke-dashoffset':-off,transform:'rotate(-90 90 75)'}));off+=C*p/100});
  s.append(sv2('text',{x:90,y:82,'text-anchor':'middle','font-size':20,'font-weight':650,fill:'var(--ink)','font-family':'var(--font-num)'},'42 %'));
  ['Organique','Direct','Réseaux','Autres'].forEach((t,i)=>{s.append(sv('rect',{x:190,y:30+i*24,width:10,height:10,rx:3,fill:'var(--c'+(i+1)+')'}));s.append(sv2('text',{x:208,y:39+i*24,'font-size':12,fill:'var(--mute)'},t+' · '+parts[i]+' %'))});return s}
 if(kind==='line'||kind==='area'){SER.forEach((d,k)=>{const pts=d.map((v,i)=>x(i)+','+y(v)).join(' ');if(kind==='area'){const id='lgg'+k;const g=sv('linearGradient',{id,x1:0,x2:0,y1:0,y2:1});g.append(sv('stop',{offset:0,'stop-color':'var(--c'+(k+1)+')','stop-opacity':.35}),sv('stop',{offset:1,'stop-color':'var(--c'+(k+1)+')','stop-opacity':0}));const df=sv('defs');df.append(g);s.append(df);s.append(sv('polygon',{points:x(0)+','+y(0)+' '+pts+' '+x(6)+','+y(0),fill:'url(#'+id+')'}))}
  s.append(sv('polyline',{points:pts,fill:'none',stroke:'var(--c'+(k+1)+')','stroke-width':2,'stroke-linejoin':'round','stroke-linecap':'round'}))});return s}
 const bw=(W-2*P)/7*.28;SER.forEach((d,k)=>d.forEach((v,i)=>{const h=H-P-y(v),bx=P+i*((W-2*P)/7)+(k?bw+2:0)+8;const r=sv('path',{d:`M${bx},${H-P} V${y(v)+4} q0,-4 4,-4 h${bw-8} q4,0 4,4 V${H-P} Z`,fill:'var(--c'+(k+1)+')'});const t=sv('title');t.textContent=MON[i]+' : '+v;r.append(t);s.append(r)}));return s}
function preview(play){const v={},attr={},fx=[];combo.bricks.map(id=>BK[id]).forEach(b=>{Object.assign(v,b.vars||{});if(b.attr){if(b.cat==='effets')fx.push(b.attr);else attr[b.cat]=b.attr}});
 const p=el('div','pv'+(play?' play':''));for(const k in v)p.style.setProperty(k,v[k]);for(const k in attr)p.dataset[k==='layout'?'layout':k]=attr[k];fx.forEach(f=>p.classList.add('fx-'+f));
 const nav=el('div','pv-nav');nav.innerHTML='<div class="pv-logo"><i></i><span>Atlas</span></div>';[['home','Accueil','12 alertes'],['chart','Ventes','+8 % cette semaine'],['users','Clients','1 284 actifs'],['gear','Réglages','Équipe, facturation']].forEach(([k,t,sub],i)=>{const a=el('a');a.href='#';a.dataset.sub=sub;if(i===1)a.className='on';a.innerHTML=ico(k)+'<span></span>';a.querySelector('span').textContent=t;a.addEventListener('click',e=>e.preventDefault());nav.append(a)});
 const m=el('div','pv-main');const hd=el('div','pv-head');hd.append(el('h3',null,'Ventes'));const tabs=el('div','pv-tabs');['Semaine','Mois','Année'].forEach((t,i)=>{const s=el('span',i===0?'on':null,t);tabs.append(s)});const bt=el('div','pv-btns');bt.append(el('button','pb2','Exporter'),el('button','pb1','Créer un rapport'));hd.append(tabs,bt);
 const g=el('div','pv-grid');let n=0;const card=(cls)=>{const c=el('div','pv-card '+cls);c.style.setProperty('--i',n++);return c};
 [['Revenu','48 260 €','+12,4 %'],['Commandes','1 932','+3,1 %'],['Panier moyen','24,98 €','+0,8 %']].forEach(([a,b,c])=>{const k=card('pv-kpi');k.append(el('small',null,a),el('b',null,b),el('em',null,c+' vs semaine dernière'));g.append(k)});
 const ch=card('pv-chart');ch.append(el('h4',null,attr.graphe==='donut'?'Origine du trafic':'Ventes par jour'),chartSVG(attr.graphe||'bars'));if(attr.graphe!=='donut'){const lg=el('div','pv-leg');['Cette semaine','Semaine dernière'].forEach((t,i)=>{const s=el('span');const d=el('i');d.style.background='var(--c'+(i+1)+')';s.append(d,document.createTextNode(t));lg.append(s)});ch.append(lg)}g.append(ch);
 const li=card('pv-list');li.append(el('h4',null,'Meilleurs produits'));const ul=el('ul');[['Carnet A5','312'],['Stylo laiton','268'],['Tote bag','190'],['Agenda 2027','154']].forEach(([a,b])=>{const l=el('li');l.append(el('b',null,a),el('span',null,b));ul.append(l)});li.append(ul);g.append(li);
 const tb=card('pv-table');tb.append(el('h4',null,'Dernières commandes'));const t=el('table');t.innerHTML='<thead><tr><th>Commande</th><th>Client</th><th>Statut</th><th style="text-align:right">Montant</th></tr></thead>';const tbd=el('tbody');
 [['#4821','Salma B.','Payée','128,00 €'],['#4820','Youssef A.','En attente','64,50 €'],['#4819','Inès K.','Payée','212,90 €']].forEach(([a,b,c,d])=>{const r=el('tr');r.append(el('td',null,a),el('td',null,b));const s=el('td');s.append(el('span','tag'+(c==='Payée'?'':' w'),c));r.append(s,el('td','n',d));tbd.append(r)});t.append(tbd);tb.append(t);g.append(tb);
 m.append(hd,g);p.append(nav,m);return p}
// consigne pour Claude
function prompt(){const bs=combo.bricks.map(id=>BK[id]),v={};bs.forEach(b=>Object.assign(v,b.vars||{}));const L=[];
 L.push('# Style à appliquer : '+(combo.name||'Mon style'),'','Applique ce style au projet sur lequel on travaille. Ne change que la présentation, jamais la logique ni les données.','Repère d\'abord comment le projet gère ses styles (CSS, Tailwind, thème Flutter `ThemeData`, Jetpack Compose, etc.) et traduis les jetons ci-dessous dans ce système, en un seul endroit, puis fais-les utiliser partout au lieu des valeurs en dur.','');
 if(Object.keys(v).length){L.push('## Jetons','','```css',':root {');for(const k in v)L.push('  '+k+': '+v[k]+';');L.push('}','```','')}
 L.push('## Briques choisies','');LG.cats.forEach(c=>{bs.filter(b=>b.cat===c.key).forEach(b=>{const src=b.src.repo==='nexus'?'brique maison':'source : ['+b.src.repo+']('+b.src.url+'), licence '+b.src.license;L.push('- **'+c.name+' : '+b.name+'.** '+b.rule+' _('+src+')_')})});
 L.push('','## Règles communes','','- Contraste AA minimum : 4,5:1 pour le texte, 3:1 pour les icônes et les traits utiles.','- Focus visible sur tout élément interactif ; tout est utilisable au clavier.','- Respecte `prefers-reduced-motion` : animations coupées ou réduites à un fondu.','- Un seul bouton principal par zone ; les libellés commencent par un verbe.','- Graphiques : une couleur par série dans l\'ordre --c1 → --c4, info-bulle au survol, axes et grille discrets.','- Inspire-toi des sources citées sans copier leur code ; respecte leur licence si tu en reprends un fichier.','','## Pour finir','','Liste les fichiers modifiés et décris en deux phrases l\'avant/après de l\'écran principal.');
 const W=warnings().filter(w=>!w.startsWith('Pas encore'));if(W.length){L.push('','## Points d\'attention','');W.forEach(w=>L.push('- '+w))}
 return L.join('\n')}
async function copyPrompt(){const t=prompt();try{await navigator.clipboard.writeText(t);toast('Consigne copiée. Colle-la dans Claude, dans ton projet.')}catch(e){const a=el('textarea');a.value=t;document.body.append(a);a.select();document.execCommand('copy');a.remove();toast('Consigne copiée.')}}
function download(){const b=new Blob([prompt()],{type:'text/markdown'});const a=el('a');a.href=URL.createObjectURL(b);a.download='style-'+(combo.name||'combo').toLowerCase().replace(/[^a-z0-9]+/g,'-')+'.md';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)}
// glisser-déposer au pointeur (souris, trackpad, tactile)
let dragMoved=false;
function dragStart(e,k,b){if(e.button!==0)return;const sx=e.clientX,sy=e.clientY;let ghost=null;dragMoved=false;
 const over=t=>{const z=document.querySelector('.lg-combo');if(z)z.classList.toggle('over',!!t)};
 const target=(x,y)=>{const t=document.elementFromPoint(x,y);return t&&t.closest('[data-drop]')};
 const move=ev=>{if(!ghost){if(Math.hypot(ev.clientX-sx,ev.clientY-sy)<5)return;dragMoved=true;ghost=k.cloneNode(true);ghost.classList.add('lg-ghost');document.body.append(ghost);k.classList.add('dragging')}
  ghost.style.left=ev.clientX+'px';ghost.style.top=ev.clientY+'px';ghost.style.display='none';over(target(ev.clientX,ev.clientY));ghost.style.display=''};
 const up=ev=>{removeEventListener('pointermove',move);removeEventListener('pointerup',up);removeEventListener('pointercancel',up);if(!ghost)return;ghost.remove();k.classList.remove('dragging');over(false);
  if(ev.type==='pointerup'&&target(ev.clientX,ev.clientY))addBrick(b.id)};
 addEventListener('pointermove',move);addEventListener('pointerup',up);addEventListener('pointercancel',up)}
// vue
let lgFilter='';
function lego(play){const w=$('styles');const keep=w.querySelector('.lg-lib');const st=keep?keep.scrollTop:0;w.replaceChildren(subtabs());
 const intro=el('div','md');intro.innerHTML=md('Compose ton style comme avec des briques : **glisse** une brique dans ton combo (ou clique dessus, ou Entrée au clavier). Une brique par catégorie, sauf les effets qui se cumulent. Quand ça te plaît, **Copier pour Claude** et colle la consigne dans le projet sur lequel tu travailles. Les sources viennent de dépôts GitHub sous licence libre, citées sur chaque brique.');w.append(intro);
 const root=el('div','lego');const lib=el('div','lg-lib');lib.setAttribute('aria-label','Briques');const q=el('input');q.type='search';q.placeholder='Filtrer : nord, verre, pixel…';q.setAttribute('aria-label','Filtrer les briques');q.value=lgFilter;lib.append(q);
 const fill=()=>{lib.querySelectorAll('.lg-cat,.lg-chips').forEach(e=>e.remove());const f=lgFilter.toLowerCase();LG.cats.forEach(c=>{const items=LG.bricks.filter(b=>b.cat===c.key&&(!f||(b.name+' '+b.desc+' '+(b.tags||[]).join(' ')+' '+b.src.repo).toLowerCase().includes(f)));if(!items.length)return;
  const h=el('div','lg-cat');h.append(document.createTextNode(c.name),el('em',null,c.single?'une seule':'plusieurs'));h.title=c.help;lib.append(h);const chips=el('div','lg-chips');
  items.forEach(b=>{const k=el('button','brick');k.draggable=true;k.setAttribute('aria-pressed',combo.bricks.includes(b.id));k.title=b.desc+(b.src.repo!=='nexus'?'\nSource : '+b.src.repo+' ('+b.src.license+')':'');
   if(b.cat==='palette'){const s=el('span','sw');['--bg','--surface','--accent','--c2','--c3'].forEach(x=>{const i=el('i');i.style.background=b.vars[x];s.append(i)});k.append(s)}k.append(document.createTextNode(b.name));
   k.draggable=false;k.addEventListener('pointerdown',e=>dragStart(e,k,b));
   k.addEventListener('click',()=>{if(dragMoved){dragMoved=false;return}combo.bricks.includes(b.id)?removeBrick(b.id):addBrick(b.id)});chips.append(k)});lib.append(chips)})};
 q.addEventListener('input',()=>{lgFilter=q.value;fill()});fill();
 const main=el('div','lg-main');const top=el('div','lg-top');const nm=el('input');nm.value=combo.name;nm.setAttribute('aria-label','Nom du combo');nm.addEventListener('input',()=>{combo.name=nm.value;saveCur()});
 const ps=el('select');ps.setAttribute('aria-label','Partir d\'un combo prêt');ps.append(new Option('Partir d\'un combo prêt…',''));LG.presets.forEach((p,i)=>ps.append(new Option(p.name,i)));ps.addEventListener('change',()=>{const p=LG.presets[ps.value];if(p){combo={name:p.name,bricks:[...p.bricks]};saveCur();lego(true)}});
 const mk=(t,f,go)=>{const b=el('button','lg-btn'+(go?' go':''),t);b.addEventListener('click',f);return b};
 top.append(nm,ps,mk('Enregistrer',()=>{const S=savedCombos().filter(c=>c.name!==combo.name);S.unshift({name:combo.name,bricks:combo.bricks});try{localStorage.setItem('nexus-combos',JSON.stringify(S.slice(0,24)))}catch(e){}toast('« '+combo.name+' » enregistré');lego()}),
  mk('Vider',()=>{combo={name:'Mon style',bricks:[]};saveCur();lego()}),mk('Télécharger .md',download),mk('Copier pour Claude',copyPrompt,true));
 const zone=el('div','lg-combo');zone.setAttribute('aria-label','Ton combo');
 LG.cats.forEach(c=>{const s=el('div','slot');s.append(el('b',null,c.name));const got=combo.bricks.map(id=>BK[id]).filter(b=>b.cat===c.key);
  if(!got.length)s.append(el('span','empty','Glisse une brique'));else{const g=el('div','got');got.forEach(b=>{const t=el('span');t.append(document.createTextNode(b.name));const x=el('button',null,'×');x.setAttribute('aria-label','Retirer '+b.name);x.addEventListener('click',()=>removeBrick(b.id));t.append(x);g.append(t)});s.append(g)}zone.append(s)});
 const pv=preview(play);
 zone.dataset.drop=1;pv.dataset.drop=1;
 const W=warnings();const wb=el('div','lg-warn');W.forEach(x=>wb.append(el('p',null,x)));
 const sv3=el('div','lg-saved');const S=savedCombos();if(S.length){sv3.append(document.createTextNode('Mes combos :'));S.forEach(c=>{const b=el('button',null,c.name);b.addEventListener('click',()=>{combo={name:c.name,bricks:c.bricks.filter(id=>BK[id])};saveCur();lego(true)});const x=el('button','x','×');x.setAttribute('aria-label','Supprimer '+c.name);x.addEventListener('click',()=>{try{localStorage.setItem('nexus-combos',JSON.stringify(savedCombos().filter(o=>o.name!==c.name)))}catch(e){}lego()});sv3.append(b,x)})}
 main.append(top,zone);if(W.length)main.append(wb);main.append(pv);if(S.length)main.append(sv3);
 root.append(lib,main);w.append(root);const nl=w.querySelector('.lg-lib');if(nl)nl.scrollTop=st}
