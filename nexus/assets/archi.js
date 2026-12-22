// --- rapport par projet : architecture interface → API → services → données → base
const AR=D.archi||{};const AR_LAYERS=[['ui','Interface'],['api','API'],['service','Services'],['data','Accès aux données'],['db','Base de données']];
const AR_KIND={uses:['utilise','#7c839b'],http:['appel HTTP','#2f6fd6'],rpc:['appelle une fonction','#0f8a9d'],reads:['lit','#16936a'],writes:['écrit','#c9701a'],fk:['relation','#8656d3'],maps:['correspond à','#7c839b'],renders:['affiche','#7c839b']};
let arSel=null,arSearch='',arNode=null,arGroup='',arMore={};
const arProjects=()=>Object.values(AR).sort((a,b)=>b.counts.links-a.counts.links||a.name.localeCompare(b.name));
function arIcon(k){return {'full-stack':'●●●','application avec base':'●●','backend':'●','interface seule':'○','scripts / bibliothèque':'·','vide':'·'}[k]||'·'}
function rapport(){const w=$('report');w.className='ar';w.replaceChildren();
 const side=el('div','ar-side');const q=el('input');q.type='search';q.placeholder='Chercher un projet';q.setAttribute('aria-label','Chercher un projet');q.value=arSearch;
 const list=el('div','ar-list');const fill=()=>{list.replaceChildren();const f=arSearch.toLowerCase();
  const ov=el('button','ar-item');ov.setAttribute('aria-current',arSel===null);ov.append(el('b',null,'Vue d\'ensemble'),el('small',null,'Pistes d\'amélioration de tous les projets'));ov.addEventListener('click',()=>{arSel=null;rapport()});list.append(ov);
  const P=arProjects().filter(a=>!f||(a.name+' '+a.summary).toLowerCase().includes(f));
  if(!Object.keys(AR).length)list.append(el('p','ar-empty','Aucune analyse. Relance « twincode app ».'));
  P.forEach(a=>{const b=el('button','ar-item');b.setAttribute('aria-current',arSel===a.name);const t=el('b',null,a.name);const c=a.counts;b.append(t,el('small',null,a.kind+(c.links?' · '+c.links+' liaisons':'')));b.addEventListener('click',()=>{arSel=a.name;arNode=null;arGroup='';arMore={};rapport();const pd=$('report').closest('.pad');if(pd)pd.scrollTop=0});list.append(b)});
  if(f&&!P.length)list.append(el('p','ar-empty','Aucun projet ne correspond.'))};
 q.addEventListener('input',()=>{arSearch=q.value;fill()});side.append(q,list);fill();
 const main=el('div','ar-main');w.append(side,main);
 if(arSel===null||!AR[arSel]){const d=el('div','md');d.innerHTML=md(D.report||'# Pas encore de rapport\n\nLance `twincode report`.');main.append(d);return}
 arPage(main,AR[arSel]);enter($('v-rapport'))}
function arPage(main,a){
 const head=el('div','ar-head');const h=el('div');h.append(el('h2',null,a.name),el('p','ar-sum',a.summary+'. '+a.files+' fichiers lus.'));
 const acts=el('div','ar-acts');const cp=el('button','lg-btn go','Copier pour Claude');cp.title='Copie le rapport en Markdown, à coller dans Claude pour qu\'il comprenne le projet';cp.addEventListener('click',async()=>{try{await navigator.clipboard.writeText('Voici l\'architecture du projet '+a.name+', générée par TwinCode. Sers-t\'en pour comprendre comment le projet est construit avant de le modifier.\n\n'+a.md);toast('Rapport de '+a.name+' copié')}catch(e){toast('Copie impossible ici')}});
 const dl=el('button','lg-btn','.md');dl.title='Télécharger le rapport en Markdown';dl.addEventListener('click',()=>{const u=URL.createObjectURL(new Blob([a.md],{type:'text/markdown'}));const x=el('a');x.href=u;x.download='architecture-'+a.name+'.md';x.click();setTimeout(()=>URL.revokeObjectURL(u),1000)});
 acts.append(cp,dl);head.append(h,acts);main.append(head);
 const st=el('div','ar-stack');[['front','Interface'],['back','Backend'],['db','Données']].forEach(([k,t])=>{if(!a.stack[k].length)return;const g=el('div');g.append(el('small',null,t));a.stack[k].forEach(x=>g.append(el('span','ar-chip',x)));st.append(g)});if(st.children.length)main.append(st);
 const c=a.counts;const tiles=el('div','ar-tiles');[['Interface',c.ui,'écrans, composants, état'],['Routes',c.routes,'points d\'entrée de l\'API'],['Services',c.service,'logique et clients'],['Tables',c.tables,'tables, collections, index'],['Liaisons',c.links,'trouvées ou déduites']].forEach(([t,v,s])=>{const d=el('div','ar-tile');d.append(el('small',null,t),el('b',null,v.toLocaleString('fr-FR')),el('span',null,s));tiles.append(d)});main.append(tiles);
 a.notes.forEach(n=>main.append(el('p','ar-note',n)));
 if(a.nodes.length)arDiagram(main,a);
 arTables(main,a)}
function arDiagram(main,a){const box=el('section','ar-card');const top=el('div','ar-ctop');top.append(el('h3',null,'Schéma'));
 const leg=el('div','ar-leg');const used=new Set(a.edges.map(e=>e.kind));Object.entries(AR_KIND).filter(([k])=>used.has(k)&&k!=='maps'&&k!=='renders').forEach(([k,[t,col]])=>{const s=el('span');const i=el('i');i.style.background=col;s.append(i,document.createTextNode(t));leg.append(s)});
 if(a.edges.some(e=>e.origin==='déduit')){const s=el('span','dash');s.append(el('i'),document.createTextNode('déduit'));leg.append(s)}top.append(leg);box.append(top);
 if(a.groups.length>1){const g=el('div','lchips ar-groups');[''].concat(a.groups).forEach(x=>{const b=el('button',null,x||'Tous les modules');b.setAttribute('aria-pressed',arGroup===x);b.addEventListener('click',()=>{arGroup=x;arNode=null;rapport()});g.append(b)});box.append(g)}
 box.append(el('p','ar-hint','Clique sur un élément pour voir son chemin, de l\'écran jusqu\'à la base. Les liens entre éléments d\'une même colonne apparaissent quand tu en sélectionnes un.'));
 const N=a.nodes.filter(n=>!arGroup||n.group===arGroup||n.layer==='db'&&a.edges.some(e=>e.to===n.id&&(a.nodes.find(m=>m.id===e.from)||{}).group===arGroup));const ids=new Set(N.map(n=>n.id));const E=a.edges.filter(e=>ids.has(e.from)&&ids.has(e.to));
 const dia=el('div','ar-dia');const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('class','ar-svg');svg.setAttribute('aria-hidden','true');dia.append(svg);
 const cols=AR_LAYERS.filter(([k])=>N.some(n=>n.layer===k));dia.style.setProperty('--cols',cols.length);
 const nodeEl={};cols.forEach(([k,t])=>{const col=el('div','ar-col');const ns=N.filter(n=>n.layer===k);col.append(el('h4',null,t+' · '+ns.length));const lim=arMore[k]?ns.length:40;
  ns.slice(0,lim).forEach(n=>{const b=el('button','ar-node t-'+k);b.dataset.id=n.id;b.append(el('b',null,n.label),el('small',null,n.type+(n.group&&!arGroup&&a.groups.length>1?' · '+n.group:'')));b.title=n.file+':'+n.line+(n.detail?'\n'+n.detail:'');b.addEventListener('click',()=>{arNode=arNode===n.id?null:n.id;mark();detail()});col.append(b);nodeEl[n.id]=b});
  if(ns.length>lim){const mo=el('button','st-more','Afficher les '+(ns.length-lim)+' autres');mo.addEventListener('click',()=>{arMore[k]=true;rapport()});col.append(mo)}dia.append(col)});
 box.append(dia);const det=el('div','ar-detail');box.append(det);main.append(box);
 const LI=Object.fromEntries(AR_LAYERS.map(([k],i)=>[k,i]));const nl=Object.fromEntries(N.map(n=>[n.id,LI[n.layer]]));
 // chemin de l'élément jusqu'à la base (vers la droite) et ce qui y mène (vers la gauche), plus ses voisins directs
 let DN=new Set(),UP=new Set();const reach=id=>{const go=(dir)=>{const s=new Set([id]);const st=[id];while(st.length){const x=st.pop();E.forEach(e=>{const [a1,b1]=dir?[e.from,e.to]:[e.to,e.from];if(a1!==x||s.has(b1))return;const ok=dir?nl[b1]>nl[x]||e.kind==='fk':nl[b1]<nl[x];if(ok){s.add(b1);st.push(b1)}})}return s};DN=go(true);UP=go(false);const s=new Set([...DN,...UP]);E.forEach(e=>{if(e.from===id)s.add(e.to);if(e.to===id)s.add(e.from)});return s};
 function draw(){const r0=dia.getBoundingClientRect();svg.setAttribute('width',dia.scrollWidth);svg.setAttribute('height',dia.scrollHeight);svg.replaceChildren();const on=arNode?reach(arNode):null;const many=E.length>260&&!arNode;const KEY=new Set(['http','rpc','reads','writes','fk']);
  E.forEach(e=>{const A=nodeEl[e.from],B=nodeEl[e.to];if(!A||!B)return;if(many&&!KEY.has(e.kind))return;if(nl[e.from]===nl[e.to]&&e.kind!=='fk'&&!(on&&(e.from===arNode||e.to===arNode)))return;const ra=A.getBoundingClientRect(),rb=B.getBoundingClientRect();
   let x1,x2;const y1=ra.top+ra.height/2-r0.top,y2=rb.top+rb.height/2-r0.top;if(rb.left>ra.right){x1=ra.right-r0.left;x2=rb.left-r0.left}else if(ra.left>rb.right){x1=ra.left-r0.left;x2=rb.right-r0.left}else{x1=ra.right-r0.left;x2=rb.right-r0.left}
   const dx=Math.max(30,Math.abs(x2-x1)/2);const same=Math.abs(ra.left-rb.left)<4;const p=document.createElementNS('http://www.w3.org/2000/svg','path');
   p.setAttribute('d',same?`M${x1},${y1} C${x1+40},${y1} ${x2+40},${y2} ${x2},${y2}`:`M${x1},${y1} C${x1+(x2>x1?dx:-dx)},${y1} ${x2-(x2>x1?dx:-dx)},${y2} ${x2},${y2}`);
   const col=(AR_KIND[e.kind]||AR_KIND.uses)[1];p.setAttribute('stroke',col);p.setAttribute('fill','none');p.setAttribute('stroke-width',on&&on.has(e.from)&&on.has(e.to)?2:1.4);if(e.origin==='déduit')p.setAttribute('stroke-dasharray','5 4');
   const hit=on&&(e.from===arNode||e.to===arNode||DN.has(e.from)&&DN.has(e.to)&&nl[e.to]>=nl[e.from]||UP.has(e.from)&&UP.has(e.to)&&nl[e.to]>nl[e.from]);p.setAttribute('opacity',on?(hit?.95:.05):.4);svg.append(p)});
  if(many&&!dia.querySelector('.ar-many'))box.insertBefore(el('p','ar-note ar-many',E.length+' liaisons : seuls les appels et les accès à la base sont tracés. Clique sur un élément pour voir aussi ses dépendances.'),dia)}
 function mark(){const on=arNode?reach(arNode):null;Object.entries(nodeEl).forEach(([id,b])=>{b.classList.toggle('dim',!!on&&!on.has(id));b.setAttribute('aria-pressed',arNode===id)});draw()}
 function detail(){det.replaceChildren();if(!arNode)return;const n=a.nodes.find(x=>x.id===arNode);if(!n)return;const lab=id=>(a.nodes.find(x=>x.id===id)||{}).label||id;
  det.append(el('h4',null,n.label),el('p','ar-file',n.type+(n.group?' · '+n.group:'')+' · '+n.file+':'+n.line));if(n.detail)det.append(el('p',null,n.detail));
  const grp=(t,list)=>{if(!list.length)return;const p=el('p');p.append(el('b',null,t+' : '),document.createTextNode([...new Set(list)].slice(0,30).join(', ')));det.append(p)};
  grp('Utilise',E.filter(e=>e.from===n.id&&(e.kind==='uses'||e.kind==='renders'||e.kind==='maps')).map(e=>lab(e.to)));grp('Utilisé par',E.filter(e=>e.to===n.id&&(e.kind==='uses'||e.kind==='renders')).map(e=>lab(e.from)));
  grp('Appelle',E.filter(e=>e.from===n.id&&e.kind==='http').map(e=>e.label+' → '+lab(e.to)));grp('Appelé par',E.filter(e=>e.to===n.id&&e.kind==='http').map(e=>lab(e.from)+' ('+e.label+')'));
  grp('Appelle les fonctions',E.filter(e=>e.from===n.id&&e.kind==='rpc').map(e=>lab(e.to)));grp('Appelée par',E.filter(e=>e.to===n.id&&e.kind==='rpc').map(e=>lab(e.from)));grp('Lit',E.filter(e=>e.from===n.id&&e.kind==='reads').map(e=>lab(e.to)));grp('Écrit',E.filter(e=>e.from===n.id&&e.kind==='writes').map(e=>lab(e.to)));
  grp('Lue par',E.filter(e=>e.to===n.id&&e.kind==='reads').map(e=>lab(e.from)));grp('Écrite par',E.filter(e=>e.to===n.id&&e.kind==='writes').map(e=>lab(e.from)));
  grp('Routes',a.routes.filter(r=>r.node===n.id).map(r=>r.method+' '+r.path));const fk=E.filter(e=>e.kind==='fk'&&(e.from===n.id||e.to===n.id)).map(e=>e.from===n.id?'→ '+lab(e.to):'← '+lab(e.from));grp('Relations',fk)}
 requestAnimationFrame(()=>{mark();detail()});if(window.ResizeObserver){const ro=new ResizeObserver(()=>draw());ro.observe(dia)}}
function arTables(main,a){const lab=id=>(a.nodes.find(x=>x.id===id)||{}).label||'';
 if(a.routes.length){const s=el('section','ar-card');s.append(el('h3',null,'Routes de l\'API · '+a.routes.length));const t=el('table','ar-tbl');t.innerHTML='<thead><tr><th>Méthode</th><th>Chemin</th><th>Gestionnaire</th><th>Appelée par</th><th>Fichier</th></tr></thead>';const tb=el('tbody');
  a.routes.forEach(r=>{const tr=el('tr');const by=a.calls.filter(c=>c.route===r.method+' '+r.path).map(c=>lab(c.from));[el('span','ar-verb v-'+r.method.toLowerCase().split(',')[0],r.method),el('code',null,r.path),document.createTextNode(r.handler+(r.group?' ('+r.group+')':'')),document.createTextNode([...new Set(by)].join(', ')||'—'),el('code','ar-f',r.file+':'+r.line)].forEach(x=>{const td=el('td');td.append(x);tr.append(td)});tb.append(tr)});t.append(tb);const sc=el('div','ar-scroll');sc.append(t);s.append(sc);main.append(s)}
 if(a.tables.length||a.engines.length){const s=el('section','ar-card');s.append(el('h3',null,'Base de données · '+a.tables.length+(a.tables.length>1?' tables ou collections':' table')));
  if(a.engines.length){const e=el('div','ar-stack');const g=el('div');g.append(el('small',null,'Moteurs'));a.engines.forEach(x=>{const c=el('span','ar-chip',x.name);c.title='Repéré par : '+x.evidence;g.append(c)});e.append(g);s.append(e)}
  const g=el('div','ar-tgrid');a.tables.forEach(t=>{const c=el('div','ar-table');const h=el('div','ar-th');h.append(el('b',null,t.name),el('small',null,t.kind+' · '+t.source));c.append(h);
   if(t.columns.length){const cl=el('div','ar-cols');t.columns.slice(0,16).forEach(x=>cl.append(el('span',null,x)));if(t.columns.length>16)cl.append(el('span','more','+'+(t.columns.length-16)));c.append(cl)}
   const ln=(k,v)=>{if(!v.length)return;const p=el('p');p.append(el('b',null,k+' '),document.createTextNode(v.join(', ')));c.append(p)};ln('Relations :',t.fks);ln('Lue par :',t.readers);ln('Écrite par :',t.writers);c.append(el('code','ar-f',t.file+':'+t.line));g.append(c)});s.append(g);main.append(s)}
 const ui=a.nodes.filter(n=>n.layer!=='db');if(ui.length){const s=el('section','ar-card');s.append(el('h3',null,'Tous les éléments · '+ui.length));const t=el('table','ar-tbl');t.innerHTML='<thead><tr><th>Couche</th><th>Nom</th><th>Type</th><th>Utilise</th><th>Fichier</th></tr></thead>';const tb=el('tbody');
  const L=Object.fromEntries(AR_LAYERS);ui.forEach(n=>{const tr=el('tr');const uses=[...new Set(a.edges.filter(e=>e.from===n.id).map(e=>lab(e.to)))].slice(0,10).join(', ');[document.createTextNode(L[n.layer]),el('b',null,n.label),document.createTextNode(n.type+(n.group?' · '+n.group:'')),document.createTextNode(uses||'—'),el('code','ar-f',n.file+':'+n.line)].forEach(x=>{const td=el('td');td.append(x);tr.append(td)});tb.append(tr)});t.append(tb);const sc=el('div','ar-scroll');sc.append(t);s.append(sc);main.append(s)}
 main.append(el('p','ar-legal','Analyse statique : trait plein = écrit tel quel dans le code ; pointillé = déduit (même chemin d\'URL, nom de table tiré du nom de classe). Aucun secret n\'est lu : les fichiers .env et les mots de passe sont ignorés.'))}
rapport();
