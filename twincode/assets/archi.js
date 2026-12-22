// --- rapport par projet : architecture interface → API → services → données → base
const AR=D.archi||{};const AR_LAYERS=[['ui','Interface'],['api','API'],['service','Services'],['data','Accès aux données'],['db','Base de données']];
const AR_KIND={uses:['utilise','#7c839b'],http:['appel HTTP','#2f6fd6'],rpc:['appelle une fonction','#0f8a9d'],reads:['lit','#16936a'],writes:['écrit','#c9701a'],fk:['relation','#8656d3'],maps:['correspond à','#7c839b'],renders:['affiche','#7c839b']};
let arSel=null,arSearch='',arNode=null,arGroup='',arMore={},arTab='apercu',arQ='',arFocus=true,arTQ='',arTSel=null,arZoom=1,arRQ='',arEQ='',arEL='',arESort=['layer',1];
const arProjects=()=>Object.values(AR).sort((a,b)=>b.counts.links-a.counts.links||a.name.localeCompare(b.name));
function arIcon(k){return {'full-stack':'●●●','application avec base':'●●','backend':'●','interface seule':'○','scripts / bibliothèque':'·','vide':'·'}[k]||'·'}
function rapport(){const w=$('report');w.className='ar';w.replaceChildren();
 const side=el('div','ar-side');const q=el('input');q.type='search';q.placeholder='Chercher un projet';q.setAttribute('aria-label','Chercher un projet');q.value=arSearch;
 const list=el('div','ar-list');const fill=()=>{list.replaceChildren();const f=arSearch.toLowerCase();
  const ov=el('button','ar-item');ov.setAttribute('aria-current',arSel===null);ov.append(el('b',null,'Vue d\'ensemble'),el('small',null,'Pistes d\'amélioration de tous les projets'));ov.addEventListener('click',()=>{arSel=null;rapport()});list.append(ov);
  const P=arProjects().filter(a=>!f||(a.name+' '+a.summary).toLowerCase().includes(f));
  if(!Object.keys(AR).length)list.append(el('p','ar-empty','Aucune analyse. Relance « twincode app ».'));
  P.forEach(a=>{const b=el('button','ar-item');b.setAttribute('aria-current',arSel===a.name);const t=el('b',null,a.name);const c=a.counts;b.append(t,el('small',null,a.kind+(c.links?' · '+c.links+' liaisons':'')));b.addEventListener('click',()=>{arSel=a.name;arNode=null;arGroup='';arMore={};arTab='apercu';arQ='';arTSel=null;arTQ='';arRQ='';arEQ='';arEL='';arZoom=1;rapport();const pd=$('report').closest('.pad');if(pd)pd.scrollTop=0});list.append(b)});
  if(f&&!P.length)list.append(el('p','ar-empty','Aucun projet ne correspond.'))};
 q.addEventListener('input',()=>{arSearch=q.value;fill()});side.append(q,list);fill();
 const main=el('div','ar-main');w.append(side,main);
 if(arSel===null||!AR[arSel]){const d=el('div','md');d.innerHTML=md(D.report||'# Pas encore de rapport\n\nLance `twincode report`.');main.append(d);return}
 arPage(main,AR[arSel]);enter($('v-rapport'))}
// re-dessine le rapport sans perdre la position de défilement
function arRedraw(){const pd=$('report').closest('.pad');const y=pd?pd.scrollTop:0;rapport();if(pd)pd.scrollTop=y}
const arLab=(a,id)=>(a.nodes.find(x=>x.id===id)||{}).label||id;
function arTabs(a){const T=[['apercu','Aperçu',null]];const ui=a.nodes.filter(n=>n.layer!=='db').length;
 if(a.nodes.length)T.push(['schema','Schéma',a.nodes.length]);if(a.tables.length||a.engines.length)T.push(['base','Base de données',a.tables.length]);
 if(a.routes.length)T.push(['routes','Routes',a.routes.length]);if(ui)T.push(['elements','Éléments',ui]);return T}
function arPage(main,a){
 const head=el('div','ar-head');const h=el('div');h.append(el('h2',null,a.name),el('p','ar-sum',a.summary+'. '+a.files+' fichiers lus.'));
 const acts=el('div','ar-acts');const cp=el('button','lg-btn go','Copier pour Claude');cp.title='Copie le rapport en Markdown, à coller dans Claude pour qu\'il comprenne le projet';cp.addEventListener('click',async()=>{try{await navigator.clipboard.writeText('Voici l\'architecture du projet '+a.name+', générée par TwinCode. Sers-t\'en pour comprendre comment le projet est construit avant de le modifier.\n\n'+a.md);toast('Rapport de '+a.name+' copié')}catch(e){toast('Copie impossible ici')}});
 const dl=el('button','lg-btn','.md');dl.title='Télécharger le rapport en Markdown';dl.addEventListener('click',()=>{const u=URL.createObjectURL(new Blob([a.md],{type:'text/markdown'}));const x=el('a');x.href=u;x.download='architecture-'+a.name+'.md';x.click();setTimeout(()=>URL.revokeObjectURL(u),1000)});
 acts.append(cp,dl);head.append(h,acts);main.append(head);
 const T=arTabs(a);if(!T.some(t=>t[0]===arTab))arTab='apercu';
 const bar=el('div','ar-tabs');bar.setAttribute('role','tablist');bar.setAttribute('aria-label','Sections du rapport');
 T.forEach(([k,t,n],i)=>{const b=el('button',null);b.setAttribute('role','tab');b.setAttribute('aria-selected',arTab===k);b.tabIndex=arTab===k?0:-1;b.append(document.createTextNode(t));if(n!=null)b.append(el('em',null,n.toLocaleString('fr-FR')));
  b.addEventListener('click',()=>arGo(k));b.addEventListener('keydown',e=>{if(e.key!=='ArrowRight'&&e.key!=='ArrowLeft')return;e.preventDefault();const j=(i+(e.key==='ArrowRight'?1:-1)+T.length)%T.length;arGo(T[j][0]);setTimeout(()=>{const x=document.querySelector('.ar-tabs [aria-selected=true]');if(x)x.focus()},0)});bar.append(b)});
 main.append(bar);const body=el('div','ar-body');body.setAttribute('role','tabpanel');main.append(body);
 ({apercu:arOverview,schema:arDiagram,base:arER,routes:arRoutes,elements:arElements})[arTab](body,a);
 main.append(el('p','ar-legal','Analyse statique : trait plein = écrit tel quel dans le code ; pointillé = déduit (même chemin d\'URL, nom de table tiré du nom de classe). Aucun secret n\'est lu : les fichiers .env et les mots de passe sont ignorés.'))}
function arGo(k,keep){arTab=k;if(!keep){arNode=null;arTSel=null}rapport();const pd=$('report').closest('.pad'),t=document.querySelector('.ar-tabs');if(pd&&t&&pd.scrollTop>t.offsetTop)pd.scrollTop=t.offsetTop-8}
// --- Aperçu : chiffres cliquables, technos, et accès direct aux éléments clés
function arOverview(body,a){
 const st=el('div','ar-stack');[['front','Interface'],['back','Backend'],['db','Données']].forEach(([k,t])=>{if(!a.stack[k].length)return;const g=el('div');g.append(el('small',null,t));a.stack[k].forEach(x=>g.append(el('span','ar-chip',x)));st.append(g)});if(st.children.length)body.append(st);
 const c=a.counts;const tiles=el('div','ar-tiles');[['Interface',c.ui,'écrans, composants, état','elements'],['Routes',c.routes,'points d\'entrée de l\'API','routes'],['Services',c.service,'logique et clients','schema'],['Tables',c.tables,'tables, collections, index','base'],['Liaisons',c.links,'trouvées ou déduites','schema']].forEach(([t,v,s,go])=>{const ok=arTabs(a).some(x=>x[0]===go)&&v;const d=el(ok?'button':'div','ar-tile');d.append(el('small',null,t),el('b',null,v.toLocaleString('fr-FR')),el('span',null,s));if(ok){d.title='Ouvrir';d.addEventListener('click',()=>arGo(go))}tiles.append(d)});body.append(tiles);
 a.notes.forEach(n=>body.append(el('p','ar-note',n)));
 const grid=el('div','ar-quick');const list=(title,items,empty)=>{const s=el('section','ar-card');s.append(el('h3',null,title));if(!items.length){s.append(el('p','ar-hint',empty));grid.append(s);return}const ul=el('div','ar-qlist');items.forEach(([l,sub,f])=>{const b=el('button','ar-qi');b.append(el('b',null,l),el('small',null,sub));b.addEventListener('click',f);ul.append(b)});s.append(ul);grid.append(s)};
 const deg={};a.edges.forEach(e=>{deg[e.from]=(deg[e.from]||0)+1;deg[e.to]=(deg[e.to]||0)+1});
 list('Tables les plus utilisées',a.tables.slice().sort((x,y)=>(y.readers.length+y.writers.length+y.fks.length)-(x.readers.length+x.writers.length+x.fks.length)).slice(0,6).map(t=>[t.name,t.columns.length+' colonnes · lue par '+t.readers.length+' · écrite par '+t.writers.length,()=>{arTSel=t.name;arGo('base',true)}]),'Aucune table trouvée.');
 list('Éléments les plus reliés',a.nodes.filter(n=>n.layer!=='db').sort((x,y)=>(deg[y.id]||0)-(deg[x.id]||0)).slice(0,6).map(n=>[n.label,n.type+' · '+(deg[n.id]||0)+' liaisons',()=>{arNode=n.id;arGo('schema',true)}]),'Aucun élément relié.');
 if(a.routes.length)list('Routes',a.routes.slice(0,6).map(r=>[r.method+' '+r.path,r.handler,()=>{arRQ=r.path;arGo('routes')}]),'');
 body.append(grid)}
// --- Schéma : colonnes par couche, filtre, et chemin seul de l'élément choisi
function arDiagram(main,a){const box=el('section','ar-card');const top=el('div','ar-ctop');
 const tools=el('div','ar-tools');const q=el('input');q.type='search';q.placeholder='Filtrer les éléments';q.setAttribute('aria-label','Filtrer les éléments du schéma');q.value=arQ;let qt;q.addEventListener('input',()=>{clearTimeout(qt);qt=setTimeout(()=>{arQ=q.value;arRedraw();const z=document.querySelector('.ar-tools input');if(z){z.focus();z.setSelectionRange(z.value.length,z.value.length)}},180)});tools.append(q);
 if(arNode){const f=el('button','lg-btn',arFocus?'Tout afficher':'Chemin seul');f.addEventListener('click',()=>{arFocus=!arFocus;arRedraw()});const x=el('button','lg-btn','Désélectionner');x.addEventListener('click',()=>{arNode=null;arRedraw()});tools.append(f,x)}
 top.append(tools);
 const leg=el('div','ar-leg');const used=new Set(a.edges.map(e=>e.kind));Object.entries(AR_KIND).filter(([k])=>used.has(k)&&k!=='maps'&&k!=='renders').forEach(([k,[t,col]])=>{const s=el('span');const i=el('i');i.style.background=col;s.append(i,document.createTextNode(t));leg.append(s)});
 if(a.edges.some(e=>e.origin==='déduit')){const s=el('span','dash');s.append(el('i'),document.createTextNode('déduit'));leg.append(s)}top.append(leg);box.append(top);
 if(a.groups.length>1){const g=el('div','lchips ar-groups');[''].concat(a.groups).forEach(x=>{const b=el('button',null,x||'Tous les modules');b.setAttribute('aria-pressed',arGroup===x);b.addEventListener('click',()=>{arGroup=x;arNode=null;arRedraw()});g.append(b)});box.append(g)}
 const N0=a.nodes.filter(n=>!arGroup||n.group===arGroup||n.layer==='db'&&a.edges.some(e=>e.to===n.id&&(a.nodes.find(m=>m.id===e.from)||{}).group===arGroup));const ids0=new Set(N0.map(n=>n.id));const E0=a.edges.filter(e=>ids0.has(e.from)&&ids0.has(e.to));
 const LI=Object.fromEntries(AR_LAYERS.map(([k],i)=>[k,i]));const nl=Object.fromEntries(N0.map(n=>[n.id,LI[n.layer]]));
 // chemin de l'élément jusqu'à la base (vers la droite) et ce qui y mène (vers la gauche), plus ses voisins directs
 let DN=new Set(),UP=new Set();const reach=id=>{const go=(dir)=>{const s=new Set([id]);const st=[id];while(st.length){const x=st.pop();E0.forEach(e=>{const [a1,b1]=dir?[e.from,e.to]:[e.to,e.from];if(a1!==x||s.has(b1))return;const ok=dir?nl[b1]>nl[x]||e.kind==='fk':nl[b1]<nl[x];if(ok){s.add(b1);st.push(b1)}})}return s};DN=go(true);UP=go(false);const s=new Set([...DN,...UP]);E0.forEach(e=>{if(e.from===id)s.add(e.to);if(e.to===id)s.add(e.from)});return s};
 if(arNode&&!ids0.has(arNode))arNode=null;const path=arNode?reach(arNode):null;
 const f=arQ.trim().toLowerCase();const N=N0.filter(n=>(!path||!arFocus||path.has(n.id))&&(!f||path&&path.has(n.id)||(n.label+' '+n.type+' '+n.file).toLowerCase().includes(f)));const ids=new Set(N.map(n=>n.id));const E=E0.filter(e=>ids.has(e.from)&&ids.has(e.to));
 box.append(el('p','ar-hint',arNode?(arFocus?'Chemin de l\'élément choisi, de l\'écran jusqu\'à la base. « Tout afficher » remet les autres éléments.':'L\'élément choisi et son chemin sont mis en avant.'):'Clique sur un élément : seul son chemin reste affiché, de l\'écran jusqu\'à la base.'));
 const KEY=new Set(['http','rpc','reads','writes','fk']);const many=E.length>260&&!arNode;
 if(many)box.append(el('p','ar-note',E.length+' liaisons : seuls les appels et les accès à la base sont tracés. Clique sur un élément pour voir aussi ses dépendances.'));
 const wrap=el('div','ar-split'+(arNode?' has-detail':''));const dia=el('div','ar-dia');const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('class','ar-svg');svg.setAttribute('aria-hidden','true');dia.append(svg);
 const cols=AR_LAYERS.filter(([k])=>N.some(n=>n.layer===k));dia.style.setProperty('--cols',Math.max(cols.length,1));
 if(!N.length)dia.append(el('p','ar-hint','Aucun élément ne correspond au filtre.'));
 const nodeEl={};cols.forEach(([k,t])=>{const col=el('div','ar-col');const ns=N.filter(n=>n.layer===k);col.append(el('h4',null,t+' · '+ns.length));const lim=arMore[k]||path?ns.length:40;
  ns.slice(0,lim).forEach(n=>{const b=el('button','ar-node t-'+k);b.dataset.id=n.id;b.append(el('b',null,n.label),el('small',null,n.type+(n.group&&!arGroup&&a.groups.length>1?' · '+n.group:'')));b.title=n.file+':'+n.line+(n.detail?'\n'+n.detail:'');b.setAttribute('aria-pressed',arNode===n.id);if(path&&!arFocus&&!path.has(n.id))b.classList.add('dim');
   b.addEventListener('click',()=>{arNode=arNode===n.id?null:n.id;arRedraw()});col.append(b);nodeEl[n.id]=b});
  if(ns.length>lim){const mo=el('button','st-more','Afficher les '+(ns.length-lim)+' autres');mo.addEventListener('click',()=>{arMore[k]=true;arRedraw()});col.append(mo)}dia.append(col)});
 wrap.append(dia);const det=el('div','ar-detail');wrap.append(det);box.append(wrap);main.append(box);
 function draw(){const r0=dia.getBoundingClientRect(),sl=dia.scrollLeft,stp=dia.scrollTop;svg.setAttribute('width',dia.scrollWidth);svg.setAttribute('height',dia.scrollHeight);svg.replaceChildren();
  E.forEach(e=>{const A=nodeEl[e.from],B=nodeEl[e.to];if(!A||!B)return;if(many&&!KEY.has(e.kind))return;if(nl[e.from]===nl[e.to]&&e.kind!=='fk'&&!(path&&(e.from===arNode||e.to===arNode)))return;const ra=A.getBoundingClientRect(),rb=B.getBoundingClientRect();
   let x1,x2;const y1=ra.top+ra.height/2-r0.top+stp,y2=rb.top+rb.height/2-r0.top+stp;if(rb.left>ra.right){x1=ra.right-r0.left;x2=rb.left-r0.left}else if(ra.left>rb.right){x1=ra.left-r0.left;x2=rb.right-r0.left}else{x1=ra.right-r0.left;x2=rb.right-r0.left}x1+=sl;x2+=sl;
   const dx=Math.max(30,Math.abs(x2-x1)/2);const same=Math.abs(ra.left-rb.left)<4;const p=document.createElementNS('http://www.w3.org/2000/svg','path');
   p.setAttribute('d',same?`M${x1},${y1} C${x1+40},${y1} ${x2+40},${y2} ${x2},${y2}`:`M${x1},${y1} C${x1+(x2>x1?dx:-dx)},${y1} ${x2-(x2>x1?dx:-dx)},${y2} ${x2},${y2}`);
   const col=(AR_KIND[e.kind]||AR_KIND.uses)[1];p.setAttribute('stroke',col);p.setAttribute('fill','none');if(e.origin==='déduit')p.setAttribute('stroke-dasharray','5 4');
   const hit=path&&(e.from===arNode||e.to===arNode||DN.has(e.from)&&DN.has(e.to)&&nl[e.to]>=nl[e.from]||UP.has(e.from)&&UP.has(e.to)&&nl[e.to]>nl[e.from]);p.setAttribute('stroke-width',hit?2:1.3);p.setAttribute('opacity',path?(hit?.95:.06):.4);svg.append(p)})}
 function detail(){det.replaceChildren();if(!arNode)return;const n=a.nodes.find(x=>x.id===arNode);if(!n)return;const lab=id=>arLab(a,id);
  const close=el('button','ar-x','Fermer');close.addEventListener('click',()=>{arNode=null;arRedraw()});det.append(close,el('h4',null,n.label),el('p','ar-file',n.type+(n.group?' · '+n.group:'')+' · '+n.file+':'+n.line));if(n.detail)det.append(el('p',null,n.detail));
  const grp=(t,list)=>{if(!list.length)return;const d=el('div','ar-dg');d.append(el('b',null,t));[...new Set(list)].slice(0,30).forEach(x=>d.append(el('span',null,x)));det.append(d)};
  grp('Utilise',E0.filter(e=>e.from===n.id&&(e.kind==='uses'||e.kind==='renders'||e.kind==='maps')).map(e=>lab(e.to)));grp('Utilisé par',E0.filter(e=>e.to===n.id&&(e.kind==='uses'||e.kind==='renders')).map(e=>lab(e.from)));
  grp('Appelle',E0.filter(e=>e.from===n.id&&e.kind==='http').map(e=>e.label+' → '+lab(e.to)));grp('Appelé par',E0.filter(e=>e.to===n.id&&e.kind==='http').map(e=>lab(e.from)+' ('+e.label+')'));
  grp('Appelle les fonctions',E0.filter(e=>e.from===n.id&&e.kind==='rpc').map(e=>lab(e.to)));grp('Appelée par',E0.filter(e=>e.to===n.id&&e.kind==='rpc').map(e=>lab(e.from)));grp('Lit',E0.filter(e=>e.from===n.id&&e.kind==='reads').map(e=>lab(e.to)));grp('Écrit',E0.filter(e=>e.from===n.id&&e.kind==='writes').map(e=>lab(e.to)));
  grp('Lue par',E0.filter(e=>e.to===n.id&&e.kind==='reads').map(e=>lab(e.from)));grp('Écrite par',E0.filter(e=>e.to===n.id&&e.kind==='writes').map(e=>lab(e.from)));
  grp('Routes',a.routes.filter(r=>r.node===n.id).map(r=>r.method+' '+r.path));const fk=E0.filter(e=>e.kind==='fk'&&(e.from===n.id||e.to===n.id)).map(e=>e.from===n.id?'→ '+lab(e.to):'← '+lab(e.from));grp('Relations',fk);
  if(n.layer==='db'&&a.tables.length){const t=el('button','lg-btn','Voir dans la base');t.addEventListener('click',()=>{arTSel=n.label;arGo('base',true)});det.append(t)}}
 requestAnimationFrame(()=>{draw();detail();const sel=arNode&&nodeEl[arNode];if(sel){const r=sel.getBoundingClientRect(),rd=dia.getBoundingClientRect();if(r.top<rd.top||r.bottom>rd.bottom)dia.scrollTop+=r.top-rd.top-rd.height/3}});
 dia.addEventListener('scroll',()=>requestAnimationFrame(draw),{passive:true});if(window.ResizeObserver){const ro=new ResizeObserver(()=>draw());ro.observe(dia)}}
// --- Base de données : tables en boîtes reliées par leurs relations, zoom, filtre, détail
function arER(main,a){const s=el('section','ar-card');const top=el('div','ar-ctop');const tools=el('div','ar-tools');
 const q=el('input');q.type='search';q.placeholder='Filtrer : table ou colonne';q.setAttribute('aria-label','Filtrer les tables');q.value=arTQ;let qt;q.addEventListener('input',()=>{clearTimeout(qt);qt=setTimeout(()=>{arTQ=q.value;arRedraw();const z=document.querySelector('.ar-tools input');if(z){z.focus();z.setSelectionRange(z.value.length,z.value.length)}},180)});tools.append(q);
 const zb=(t,lab,f)=>{const b=el('button','lg-btn ar-z',t);b.setAttribute('aria-label',lab);b.title=lab;b.addEventListener('click',f);return b};
 tools.append(zb('−','Dézoomer',()=>{arZoom=Math.max(.4,+(arZoom-.15).toFixed(2));arRedraw()}),zb(Math.round(arZoom*100)+' %','Taille réelle',()=>{arZoom=1;arRedraw()}),zb('+','Zoomer',()=>{arZoom=Math.min(1.6,+(arZoom+.15).toFixed(2));arRedraw()}),zb('Ajuster','Ajuster le schéma à la largeur',()=>{const w=document.querySelector('.er-wrap'),c=document.querySelector('.er-canvas');if(!w||!c)return;const nat=c.getBoundingClientRect().width/arZoom;arZoom=Math.max(.4,Math.min(1.6,+((w.clientWidth-24)/nat).toFixed(2)));arRedraw()}));top.append(tools);
 if(a.engines.length){const e=el('div','ar-stack');const g=el('div');g.append(el('small',null,'Moteurs'));a.engines.forEach(x=>{const c=el('span','ar-chip',x.name);c.title='Repéré par : '+x.evidence;g.append(c)});e.append(g);top.append(e)}
 s.append(top);
 if(!a.tables.length){s.append(el('p','ar-hint','Aucune table trouvée dans le code : seul le moteur de base de données a été repéré.'));main.append(s);return}
 // ordre : les tables reliées côte à côte (composantes par taille, puis parcours en largeur)
 const key=x=>x.toLowerCase().replace(/[^a-z0-9]/g,'');const byKey={};a.tables.forEach(t=>{byKey[key(t.name)]=t;if(t.entity)byKey[key(t.entity)]=byKey[key(t.entity)]||t});
 const fkT=t=>t.fks.map(f=>byKey[key(f)]||byKey[key(f)+'s']||byKey[key(f).replace(/s$/,'')]).filter(x=>x&&x!==t);
 const adj=new Map(a.tables.map(t=>[t,new Set()]));a.tables.forEach(t=>fkT(t).forEach(u=>{adj.get(t).add(u);adj.get(u).add(t)}));
 const seen=new Set(),comps=[];a.tables.forEach(t=>{if(seen.has(t))return;const c=[],qq=[t];seen.add(t);while(qq.length){const x=qq.shift();c.push(x);[...adj.get(x)].sort((m,n)=>adj.get(n).size-adj.get(m).size).forEach(y=>{if(!seen.has(y)){seen.add(y);qq.push(y)}})}comps.push(c)});
 comps.sort((x,y)=>y.length-x.length);const order=comps.flat();
 const f=arTQ.trim().toLowerCase();const match=t=>!f||(t.name+' '+t.columns.join(' ')).toLowerCase().includes(f);
 const sel=arTSel&&a.tables.find(t=>t.name===arTSel);const near=sel?new Set([sel,...adj.get(sel)]):null;
 s.append(el('p','ar-hint',a.tables.length+' tables · '+order.filter(t=>fkT(t).length).length+' avec des relations. Clique sur une table pour voir ses colonnes, qui la lit et qui l\'écrit. Fais glisser le fond pour te déplacer.'));
 const split=el('div','ar-split'+(sel?' has-detail':''));const wrapE=el('div','er-wrap');const can=el('div','er-canvas');can.style.zoom=arZoom;const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('class','ar-svg');svg.setAttribute('aria-hidden','true');can.append(svg);
 const box={};order.forEach(t=>{const b=el('button','er-t');b.setAttribute('aria-pressed',sel===t);if(!match(t)||near&&!near.has(t))b.classList.add('dim');
  const h=el('div','er-h');h.append(el('b',null,t.name),el('small',null,t.kind));b.append(h);
  const fkc=new Set(fkT(t).flatMap(u=>[key(u.name)+'id',key(u.name).replace(/s$/,'')+'id',key(u.entity||'')+'id']));
  const cols=t.columns.slice(0,12);cols.forEach(c=>{const r=el('div','er-c');const k=key(c);const tag=k==='id'?'PK':fkc.has(k)||/_id$/.test(c)&&k!=='id'?'FK':'';r.append(el('span',null,c));if(tag)r.append(el('em',tag==='PK'?'pk':'fk',tag));b.append(r)});
  if(t.columns.length>12)b.append(el('div','er-c more','+'+(t.columns.length-12)+' colonnes'));if(!t.columns.length)b.append(el('div','er-c more','colonnes non lues'));
  const io=el('div','er-io');io.append(el('span',null,'lue '+t.readers.length),el('span',null,'écrite '+t.writers.length));b.append(io);
  b.addEventListener('click',()=>{arTSel=arTSel===t.name?null:t.name;arRedraw()});can.append(b);box[t.name]=b});
 wrapE.append(can);const det=el('div','ar-detail');split.append(wrapE,det);s.append(split);main.append(s);
 // glisser pour se déplacer
 let drag=null;wrapE.addEventListener('pointerdown',e=>{if(e.target.closest('.er-t'))return;drag={x:e.clientX,y:e.clientY,l:wrapE.scrollLeft,t:wrapE.scrollTop};wrapE.classList.add('grab');wrapE.setPointerCapture(e.pointerId)});
 wrapE.addEventListener('pointermove',e=>{if(!drag)return;wrapE.scrollLeft=drag.l-(e.clientX-drag.x);wrapE.scrollTop=drag.t-(e.clientY-drag.y)});['pointerup','pointercancel'].forEach(v=>wrapE.addEventListener(v,()=>{drag=null;wrapE.classList.remove('grab')}));
 function draw(){svg.replaceChildren();svg.setAttribute('width',can.scrollWidth);svg.setAttribute('height',can.scrollHeight);
  const defs=document.createElementNS('http://www.w3.org/2000/svg','defs');defs.innerHTML='<marker id="erA" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#8656d3"/></marker>';svg.append(defs);
  order.forEach(t=>fkT(t).forEach(u=>{const A=box[t.name],B=box[u.name];if(!A||!B)return;const ax=A.offsetLeft,ay=A.offsetTop,bx=B.offsetLeft,by=B.offsetTop;
   let x1,x2,y1=ay+18,y2=by+18;if(bx>ax+A.offsetWidth/2){x1=ax+A.offsetWidth;x2=bx}else if(bx+B.offsetWidth<ax+A.offsetWidth/2){x1=ax;x2=bx+B.offsetWidth}else{x1=ax+A.offsetWidth;x2=bx+B.offsetWidth;}
   const same=Math.abs(ax-bx)<4;const dx=same?46:Math.max(30,Math.abs(x2-x1)/2);const p=document.createElementNS('http://www.w3.org/2000/svg','path');
   p.setAttribute('d',same?`M${x1},${y1} C${x1+dx},${y1} ${x2+dx},${y2} ${x2},${y2}`:`M${x1},${y1} C${x1+(x2>x1?dx:-dx)},${y1} ${x2-(x2>x1?dx:-dx)},${y2} ${x2},${y2}`);
   const on=!sel||t===sel||u===sel;p.setAttribute('stroke','#8656d3');p.setAttribute('fill','none');p.setAttribute('stroke-width',sel&&on?2:1.4);p.setAttribute('opacity',on?.85:.1);p.setAttribute('marker-end','url(#erA)');svg.append(p)}))}
 function detail(){det.replaceChildren();if(!sel)return;const t=sel;const close=el('button','ar-x','Fermer');close.addEventListener('click',()=>{arTSel=null;arRedraw()});
  det.append(close,el('h4',null,t.name),el('p','ar-file',t.kind+' · '+t.source+(t.entity?' · entité '+t.entity:'')+' · '+t.file+':'+t.line));
  const grp=(k,v)=>{if(!v.length)return;const d=el('div','ar-dg');d.append(el('b',null,k));v.forEach(x=>d.append(el('span',null,x)));det.append(d)};
  grp('Colonnes · '+t.columns.length,t.columns);grp('Relations vers',fkT(t).map(u=>u.name).concat(t.fks.filter(x=>!fkT(t).some(u=>key(u.name)===key(x)))));grp('Référencée par',order.filter(u=>fkT(u).includes(t)).map(u=>u.name));grp('Lue par',t.readers);grp('Écrite par',t.writers)}
 requestAnimationFrame(()=>{draw();detail();const b=sel&&box[sel.name];if(b){wrapE.scrollTop=Math.max(0,b.offsetTop*arZoom-40);wrapE.scrollLeft=Math.max(0,b.offsetLeft*arZoom-40)}});if(window.ResizeObserver){const ro=new ResizeObserver(()=>draw());ro.observe(can)}}
// --- Routes : tableau filtrable
function arRoutes(main,a){const s=el('section','ar-card');const top=el('div','ar-ctop');top.append(el('h3',null,'Routes de l\'API · '+a.routes.length));const tools=el('div','ar-tools');const q=el('input');q.type='search';q.placeholder='Filtrer : méthode, chemin, gestionnaire';q.setAttribute('aria-label','Filtrer les routes');q.value=arRQ;tools.append(q);top.append(tools);s.append(top);
 const t=el('table','ar-tbl');t.innerHTML='<thead><tr><th>Méthode</th><th>Chemin</th><th>Gestionnaire</th><th>Appelée par</th><th>Fichier</th></tr></thead>';const tb=el('tbody');t.append(tb);const sc=el('div','ar-scroll');sc.append(t);s.append(sc);const cnt=el('p','ar-hint');s.append(cnt);main.append(s);
 const fill=()=>{tb.replaceChildren();const f=arRQ.trim().toLowerCase();const R=a.routes.filter(r=>!f||(r.method+' '+r.path+' '+r.handler+' '+(r.group||'')).toLowerCase().includes(f));
  R.forEach(r=>{const tr=el('tr');const by=a.calls.filter(c=>c.route===r.method+' '+r.path).map(c=>arLab(a,c.from));[el('span','ar-verb v-'+r.method.toLowerCase().split(',')[0],r.method),el('code',null,r.path),document.createTextNode(r.handler+(r.group?' ('+r.group+')':'')),document.createTextNode([...new Set(by)].join(', ')||'—'),el('code','ar-f',r.file+':'+r.line)].forEach(x=>{const td=el('td');td.append(x);tr.append(td)});
   if(r.node){tr.classList.add('ar-link');tr.title='Voir son chemin dans le schéma';tr.addEventListener('click',()=>{arNode=r.node;arGo('schema',true)})}tb.append(tr)});cnt.textContent=R.length===a.routes.length?'':R.length+' sur '+a.routes.length};
 q.addEventListener('input',()=>{arRQ=q.value;fill()});fill()}
// --- Éléments : tableau filtrable et triable
function arElements(main,a){const ui=a.nodes.filter(n=>n.layer!=='db');const L=Object.fromEntries(AR_LAYERS);const LI=Object.fromEntries(AR_LAYERS.map(([k],i)=>[k,i]));
 const s=el('section','ar-card');const top=el('div','ar-ctop');top.append(el('h3',null,'Tous les éléments · '+ui.length));const tools=el('div','ar-tools');const q=el('input');q.type='search';q.placeholder='Filtrer : nom, type, fichier';q.setAttribute('aria-label','Filtrer les éléments');q.value=arEQ;
 const ly=el('select');ly.setAttribute('aria-label','Couche');ly.append(new Option('Toutes les couches',''));AR_LAYERS.filter(([k])=>k!=='db'&&ui.some(n=>n.layer===k)).forEach(([k,t])=>ly.append(new Option(t,k)));ly.value=arEL;tools.append(q,ly);top.append(tools);s.append(top);
 const uses={};a.edges.forEach(e=>{(uses[e.from]=uses[e.from]||new Set()).add(arLab(a,e.to))});
 const cols=[['layer','Couche'],['label','Nom'],['type','Type'],['uses','Utilise'],['file','Fichier']];const t=el('table','ar-tbl');const th=el('thead');const hr=el('tr');
 cols.forEach(([k,lab])=>{const c=el('th');if(k==='uses'){c.textContent=lab}else{const b=el('button','ar-sort',lab);const on=arESort[0]===k;b.setAttribute('aria-sort',on?(arESort[1]>0?'ascending':'descending'):'none');if(on)b.append(el('i',null,arESort[1]>0?' ↑':' ↓'));b.addEventListener('click',()=>{arESort=[k,on?-arESort[1]:1];arRedraw()});c.append(b)}hr.append(c)});th.append(hr);t.append(th);
 const tb=el('tbody');t.append(tb);const sc=el('div','ar-scroll');sc.append(t);s.append(sc);const cnt=el('p','ar-hint');s.append(cnt);main.append(s);
 const val=(n,k)=>k==='layer'?LI[n.layer]:k==='file'?n.file+':'+String(n.line).padStart(6,'0'):(n[k]||'').toLowerCase();
 const fill=()=>{tb.replaceChildren();const f=arEQ.trim().toLowerCase();const R=ui.filter(n=>(!arEL||n.layer===arEL)&&(!f||(n.label+' '+n.type+' '+n.file+' '+(n.group||'')).toLowerCase().includes(f)));
  const [k,d]=arESort;R.sort((x,y)=>{const p=val(x,k),r=val(y,k);return (p<r?-1:p>r?1:0)*d||x.label.localeCompare(y.label)});
  R.slice(0,600).forEach(n=>{const tr=el('tr','ar-link');tr.title='Voir son chemin dans le schéma';[document.createTextNode(L[n.layer]),el('b',null,n.label),document.createTextNode(n.type+(n.group?' · '+n.group:'')),document.createTextNode([...(uses[n.id]||[])].slice(0,10).join(', ')||'—'),el('code','ar-f',n.file+':'+n.line)].forEach(x=>{const td=el('td');td.append(x);tr.append(td)});
   tr.addEventListener('click',()=>{arNode=n.id;arGo('schema',true)});tb.append(tr)});cnt.textContent=(R.length!==ui.length?R.length+' sur '+ui.length:'')+(R.length>600?' · 600 premiers affichés, affine le filtre':'')};
 q.addEventListener('input',()=>{arEQ=q.value;fill()});ly.addEventListener('change',()=>{arEL=ly.value;fill()});fill()}
rapport();
