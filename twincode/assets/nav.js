// --- navigation entre les vues : un projet actif partagé, des sauts d'une vue à l'autre, clavier
// Le projet choisi dans le Rapport, les Circuits, les Améliorations ou la Recherche devient le projet actif
// des autres vues. « Tous les projets » / « Vue d'ensemble » le retire.
const PA={get(){try{return localStorage.getItem('twincode-projet')||''}catch(e){return ''}},
 set(p){if(p===PA.get())return;try{p?localStorage.setItem('twincode-projet',p):localStorage.removeItem('twincode-projet')}catch(e){}paSync()}};
const hasOpt=(s,v)=>!!s&&[...s.options].some(o=>o.value===v);
let impNone='';
function paSync(){const p=PA.get();
 if(p&&hasOpt($('circ'),p)&&$('circ').value!==p){$('circ').value=p;if($('circframe').src)loadCircuit()}
 if(hasOpt($('ip'),p)&&$('ip').value!==p){impNone='';$('ip').value=p;imps()}
 else if(p&&!hasOpt($('ip'),p)&&impNone!==p){impNone=p;$('ip').value='';imps()}
 if(p&&AR[p]&&arSel!==p){arSel=p;arNode=null;arGroup='';arMore={};arTab='apercu';arQ='';arTSel=null;arTQ='';arRQ='';arEQ='';arEL='';arZoom=1;rapport()}
 document.querySelectorAll('.pcard[data-name],.prj[data-name]').forEach(k=>k.classList.toggle('pa',k.dataset.name===p))}
$('circ').addEventListener('change',()=>PA.set($('circ').value));
$('ip').addEventListener('change',()=>{impMax=150;impNone='';PA.set($('ip').value);imps()});
$('qp').addEventListener('change',()=>{PA.set($('qp').value);setTitle();if($('q').value.trim().length<2)searchHome()});
// le Rapport choisit son projet dans sa propre liste
$('report').addEventListener('click',e=>{if(e.target.closest('.ar-item'))setTimeout(()=>PA.set(arSel||''),0)});

// ouvrir une vue sur un projet donné
function openOn(v,p){PA.set(p);show(v);if(v==='circuits'&&$('circ').value!==p&&hasOpt($('circ'),p)){$('circ').value=p;loadCircuit()}}
function jumpBtns(p,cls){const box=el('div',cls||'jumps');const n=D.improvements.filter(c=>c.project===p&&!DONE.has(c.id)).length;
 const J=[['rapport','Rapport',!!AR[p]],['circuits','Circuit',D.circuits.includes(p)],['ameliorations','Améliorations'+(n?' '+n:''),n>0]];
 J.forEach(([v,t,ok])=>{if(!ok)return;const b=el('button','jump',t);b.title=({rapport:'Architecture de ',circuits:'Circuit neuronal de ',ameliorations:'Améliorations de '})[v]+p;b.addEventListener('click',e=>{e.stopPropagation();openOn(v,p)});box.append(b)});return box}

// --- Rapport : liens vers les autres vues du même projet
const _arPage=arPage;arPage=function(main,a){_arPage(main,a);const acts=main.querySelector('.ar-acts');if(acts){const j=jumpBtns(a.name);[...j.querySelectorAll('.jump')].filter(b=>b.textContent==='Rapport').forEach(b=>b.remove());acts.prepend(j)}};

// --- Projets : un bouton Rapport sur chaque carte, et l'intro du README sans sa syntaxe Markdown
const _pjActions=pjActions;pjActions=function(c){const a=_pjActions(c);if(AR[c.name]){const b=el('button',null,'Rapport');b.title='Architecture de '+c.name;b.addEventListener('click',e=>{e.stopPropagation();openOn('rapport',c.name)});a.prepend(b)}
 a.querySelectorAll('button').forEach(b=>{if(b.textContent==='Circuit'||b.textContent==='Améliorations')b.addEventListener('click',()=>PA.set(c.name),true)});return a};
const cleanIntro=s=>s.replace(/\p{Extended_Pictographic}\uFE0F?/gu,'').replace(/(^|\s)(#{1,6}|[-*+]|\d+\.)\s+/g,'$1').replace(/[*_`]{1,3}([^*_`]+)[*_`]{1,3}/g,'$1').replace(/\[([^\]]+)\]\([^)]*\)/g,'$1').replace(/\s{2,}/g,' ').trim();
(D.cards||[]).forEach(c=>{if(c.intro)c.intro=cleanIntro(c.intro)});

// --- Recherche : un point de départ quand le champ est vide
const RQ_KEY='twincode-recherches';const recent=()=>{try{return JSON.parse(localStorage.getItem(RQ_KEY)||'[]')}catch(e){return []}};
function remember(q){const r=[q,...recent().filter(x=>x!==q)].slice(0,6);try{localStorage.setItem(RQ_KEY,JSON.stringify(r))}catch(e){}}
function searchHome(){const r=$('results');r.replaceChildren();const w=el('div','qhome');
 const row=(t,items,go)=>{if(!items.length)return;const s=el('div','qrow');s.append(el('h3',null,t));const l=el('div','qchips');items.forEach(x=>{const b=el('button','jump',x);b.addEventListener('click',()=>go(x));l.append(b)});s.append(l);w.append(s)};
 const ask=q=>{$('q').value=q;search();$('q').focus()};
 row('Tes dernières recherches',recent(),ask);
 row('Exemples',['connexion utilisateur','hacher un mot de passe','envoyer un email','lire un fichier pdf','appel à la base de données','gestion des erreurs'],ask);
 const P=(D.cards||[]).filter(c=>c.last).sort((a,b)=>b.last.localeCompare(a.last)).slice(0,6).map(c=>c.name);
 row('Chercher dans un projet récent',P,p=>{$('qp').value=p;PA.set(p);$('q').focus()});
 const HP={};(D.cards||[]).slice().sort((a,b)=>(b.last||'').localeCompare(a.last||'')).forEach(c=>(c.hubs||[]).slice(0,3).forEach(h=>{if(!(h in HP)&&h.length>3)HP[h]=c.name}));
 row('Méthodes clés de tes projets, à ouvrir dans leur circuit',Object.keys(HP).slice(0,12),h=>circuitOn(HP[h],h));
 w.lastChild&&w.lastChild.querySelectorAll('.jump').forEach(b=>{const pr=HP[b.textContent];b.title='Ouvrir dans le circuit de '+pr;b.append(el('small','qproj',pr))});
 w.append(el('p','meta','Décris ce que fait le code, en français ou en anglais. Touche / pour revenir ici, ⌘K pour tout chercher.'));r.append(w)}
const _search=search;search=async function(){const q=$('q').value.trim();if(q.length<2){searchHome();return}await _search();if($('qp').value&&!$('results').querySelector('.res')){const b=el('button','jump','Chercher dans tous les projets');b.addEventListener('click',()=>{$('qp').value='';search()});$('results').append(b)}clearTimeout(search.t);search.t=setTimeout(()=>{if($('q').value.trim()===q&&$('results').querySelector('.res'))remember(q)},1500)};
$('q').addEventListener('keydown',e=>{if(e.key==='Enter'){const q=$('q').value.trim();if(q.length>=2)remember(q)}});

// --- Améliorations : rangées par projet, un seul bouton en avant (celui de la ligne survolée), clavier j/k
const _imps=imps;imps=function(){_imps();const w=$('imp');if($('ik').value==='découper'){const pj=$('ip').value;const C=(D.cards||[]).filter(c=>!pj||c.name===pj);const tot=C.reduce((a,c)=>a+(c.long||0),0);const n=D.improvements.filter(x=>x.kind==='découper'&&(!pj||x.project===pj)).length;if(n&&tot>n){const m=el('p','imp-none');m.textContent='Ce sont les '+n+' plus longues des '+tot.toLocaleString('fr-FR')+' fonctions de plus de 50 lignes'+(pj?' de '+pj:'')+' : la liste des pistes est plafonnée pour rester utile.';w.prepend(m)}}if(impNone&&!$('ip').value){const n=el('p','imp-none');n.append(el('b',null,impNone),document.createTextNode(' n\'a aucune amélioration ouverte. Voici celles de tous les projets.'));w.prepend(n)}const rows=[...w.querySelectorAll('.imp')];if(!rows.length){if($('ip').value||$('ik').value){const b=el('button','jump','Voir toutes les améliorations');b.addEventListener('click',()=>{$('ik').value='';PA.set('');$('ip').value='';imps()});w.append(el('p','meta','Aucune amélioration ouverte avec ces filtres.'),b)}return}
 {const pf=$('ip').value,kf=$('ik').value,sd=$('idone').checked;D.improvements.filter(c=>(!pf||c.project===pf)&&(!kf||c.kind===kf)&&(sd||!DONE.has(c.id))).slice(0,rows.length).forEach((c,i)=>{rows[i].dataset.id=c.id})}
 const intro=w.querySelector(':scope>p.meta');if(intro){const n=parseInt(intro.textContent)||rows.length;intro.textContent=n+' amélioration'+(n>1?'s':'')+(n>rows.length?' (les '+rows.length+' premières affichées)':'')+'. Rien ne se lance sans ton clic : Claude Code s\'ouvre dans le projet et montre le diff avant tout commit. Touche ? pour les raccourcis clavier.'}
 if(!$('ip').value){const pj=d=>((d.querySelector(':scope>.meta')||{}).textContent||'').split(' · ')[0];const order=[...new Set(rows.map(pj))];const by=p=>rows.filter(d=>pj(d)===p);order.forEach(p=>by(p).forEach(d=>w.append(d)));let last=null;[...w.querySelectorAll('.imp')].forEach(d=>{const p=pj(d);if(p!==last){const n=by(p).length;const h=el('h3','imp-g');const b=el('button','imp-gn',p);b.title='Voir seulement '+p;b.addEventListener('click',()=>{PA.set(p)});const cc=(D.cards||[]).find(x=>x.name===p);h.append(b);if(cc)h.append(hbadge(cc));h.append(el('span','meta',n+' ligne'+(n>1?'s':'')+' affichée'+(n>1?'s':'')));h.append(jumpBtns(p,'jumps imp-j'));h.querySelectorAll('.jump').forEach(x=>{if(x.textContent.startsWith('Améliorations'))x.remove()});d.before(h);last=p}const m=d.querySelector(':scope>.meta');if(m&&m.textContent.startsWith(p+' · '))m.textContent=m.textContent.slice(p.length+3)})}
 rows.forEach(d=>{d.tabIndex=0});
 {const n=parseInt((intro||{}).textContent)||0;if(n>rows.length){const b=el('button','jump imp-more','Afficher les '+n+' améliorations');b.addEventListener('click',()=>{impMax=1e9;imps()});w.append(b)}}};
$('imp').addEventListener('keydown',e=>{const d=e.target.closest&&e.target.closest('.imp');if(!d||e.target!==d||e.metaKey||e.ctrlKey||e.altKey)return;const rows=[...$('imp').querySelectorAll('.imp')];const i=rows.indexOf(d);
 const go=j=>{const r=rows[Math.max(0,Math.min(rows.length-1,j))];if(r){r.focus();r.scrollIntoView({block:'nearest'})}};
 const btn=t=>[...d.querySelectorAll('.acts button')].find(b=>b.textContent.startsWith(t));
 if(e.key==='j'||e.key==='ArrowDown'){e.preventDefault();go(i+1)}else if(e.key==='k'||e.key==='ArrowUp'){e.preventDefault();go(i-1)}
 else if(e.key==='Enter'){const b=d.querySelector('.acts .go');if(b&&!b.disabled){e.preventDefault();b.click()}}
 else if(e.key==='c'){const b=btn('Copier');if(b){e.preventDefault();b.click()}}
 else if(e.key==='f'){const b=btn('Fait')||btn('Rouvrir');if(b){e.preventDefault();const id=i;b.click();setTimeout(()=>go(id),0)}}});

// les filtres des Améliorations rappellent la version groupée
['ik','idone'].forEach(id=>$(id).addEventListener('change',()=>imps()));
// marque le projet actif dans la liste des projets, à chaque rendu
new MutationObserver(()=>{const p=PA.get();document.querySelectorAll('#projets [data-name]').forEach(k=>k.classList.toggle('pa',k.dataset.name===p))}).observe($('projets'),{childList:true,subtree:true});
// « Fait » s'annule depuis un petit message, plutôt qu'une confirmation
$('imp').addEventListener('click',e=>{const b=e.target.closest('.acts button');if(!b||b.textContent!=='Fait')return;const d=b.closest('.imp');const id=d&&d.dataset.id;if(!id)return;
 setTimeout(()=>{undoToast('Marqué fait',()=>{DONE.delete(id);saveDone();imps()})},0)});
function undoToast(t,undo){toast(t);const e=$('lgtoast');if(!e)return;const u=el('button','toast-undo','Annuler');u.addEventListener('click',()=>{undo();e.classList.remove('on')});e.append(' ',u);clearTimeout(toastT);toastT=setTimeout(()=>e.classList.remove('on'),4500)}
// « ? » : la liste des raccourcis
const KEYS=[['1 à 9','aller à une vue'],['/','Recherche'],['⌘K','tout chercher : projets, vues, méthodes, actions'],['[','réduire ou épingler la barre'],[']','panneau du graphe'],['j / k','ligne suivante, précédente (Améliorations)'],['Entrée','lancer la ligne'],['c','copier la consigne'],['f','marquer fait'],['Échap','fermer'],['?','cette aide']];
function keysHelp(){let d=$('keyshelp');if(d){d.remove();return}d=el('div','keyshelp');d.id='keyshelp';d.setAttribute('role','dialog');d.setAttribute('aria-label','Raccourcis clavier');const box=el('div','kh-box');box.append(el('h2',null,'Raccourcis clavier'));const dl=el('dl');KEYS.forEach(([k,t])=>{dl.append(el('dt',null,k),el('dd',null,t))});const x=el('button','jump','Fermer');x.addEventListener('click',()=>d.remove());box.append(dl,x);d.append(box);d.addEventListener('click',e=>{if(e.target===d)d.remove()});document.body.append(d);x.focus()}
document.addEventListener('keydown',e=>{if(e.target.matches&&e.target.matches('input,select,textarea'))return;if(e.key==='?'){e.preventDefault();keysHelp()}else if(e.key==='Escape'&&$('keyshelp'))$('keyshelp').remove()});
// j / k dès l'arrivée sur l'onglet, sans avoir à cliquer une ligne
document.addEventListener('keydown',e=>{if(!$('v-ameliorations').classList.contains('on')||e.metaKey||e.ctrlKey||e.altKey)return;if(e.target.matches&&e.target.matches('input,select,textarea,button,.imp'))return;
 if(e.key==='j'||e.key==='k'||e.key==='ArrowDown'){const r=$('imp').querySelector('.imp');if(r){e.preventDefault();r.focus();r.scrollIntoView({block:'nearest'})}}});
// --- état initial
imps();paSync();if(!$('q').value.trim())searchHome();

// --- le titre de l'onglet du navigateur suit la vue et le projet actif
const VTITLE={recherche:'Recherche',suivi:'Suivi',projets:'Projets',graphe:'Graphe',circuits:'Circuits',stats:'Statistiques',ameliorations:'Améliorations',rapport:'Rapport',styles:'Styles'};
function viewProj(v){return v==='rapport'?(arSel||''):v==='circuits'?$('circ').value:v==='ameliorations'?$('ip').value:''}
function setTitle(){const v=views.find(x=>$('v-'+x).classList.contains('on'))||'suivi';const p=viewProj(v);let t=VTITLE[v];
 if(v==='recherche'){const q=$('q').value.trim();if(q.length>=2)t+=' « '+q+' »'}
 if(v==='recherche'){if($('qp').value)t+=' · '+$('qp').value}else if(p)t+=' · '+p;document.title=t+' — TwinCode'}
const _show=show;show=function(v,nav){_show(v,nav);setTitle()};
const _paSync=paSync;paSync=function(){_paSync();setTitle()};
$('q').addEventListener('input',()=>{clearTimeout(setTitle.t);setTitle.t=setTimeout(setTitle,400)});
setTitle();

// --- palette ⌘K : projets récents et actions directes ; « @ » pour les projets, « > » pour les actions
const PR_KEY='twincode-projets-recents';const recentP=()=>{try{return JSON.parse(localStorage.getItem(PR_KEY)||'[]')}catch(e){return []}};
const _paSet=PA.set;PA.set=function(p){if(p){const r=[p,...recentP().filter(x=>x!==p)].slice(0,6);try{localStorage.setItem(PR_KEY,JSON.stringify(r))}catch(e){}}_paSet(p)};
const ALLP=[...new Set([...(D.cards||[]).map(c=>c.name),...Object.keys(AR),...D.circuits])].sort((a,b)=>a.localeCompare(b));
function projItems(p,all){const n=D.improvements.filter(c=>c.project===p&&!DONE.has(c.id)).length;const it=[];
 if(AR[p])it.push({t:p,s:'Ouvrir le rapport',go:()=>openOn('rapport',p)});
 if(all&&D.circuits.includes(p))it.push({t:p,s:'Ouvrir le circuit',go:()=>openOn('circuits',p)});
 if(all&&n)it.push({t:p,s:n+' amélioration'+(n>1?'s':''),go:()=>openOn('ameliorations',p)});
 if(!it.length)it.push({t:p,s:'Chercher dans ce projet',go:()=>{PA.set(p);show('recherche')}});return it}
function actionItems(){const R=document.documentElement;return [
 {t:'Changer de thème',s:'action',go:()=>$('theme').click()},
 {t:R.classList.contains('side-mini')?'Épingler la barre latérale':'Réduire la barre latérale',s:'action  [',go:()=>$('sidetog').click()},
 {t:'Tous les projets',s:'action : retirer le projet actif',go:()=>PA.set('')},
 ...views.map(v=>({t:VTITLE[v],s:'aller à la vue  '+(views.indexOf(v)+1),go:()=>show(v)}))]}
palRender=function(){const raw=palq.value.trim(),mode=raw[0]==='@'?'p':raw[0]==='>'?'a':'',q=(mode?raw.slice(1):raw).trim().toLowerCase();let res=[];
 const P=ALLP.filter(p=>!q||p.toLowerCase().includes(q));
 if(!q&&!mode){const pa=PA.get();if(pa)res.push(...projItems(pa,true).map(x=>({...x,s:'projet actif · '+x.s})));
  recentP().filter(p=>p!==pa&&ALLP.includes(p)).slice(0,4).forEach(p=>res.push({...projItems(p,false)[0],s:'récent · '+projItems(p,false)[0].s}));
  res.push(...actionItems())}
 else if(mode==='p')P.slice(0,6).forEach(p=>res.push(...projItems(p,true)));
 else if(mode==='a')res=actionItems().filter(x=>x.t.toLowerCase().includes(q));
 else{P.slice(0,3).forEach(p=>res.push(...projItems(p,true)));res.push(...actionItems().filter(x=>x.t.toLowerCase().includes(q)));
  if(q.length>=2)res=res.concat(lexical(q,'').slice(0,6).map(({s})=>({t:s.n,s:s.p+' · '+String(s.f).split('/').pop()+':'+s.l+' · circuit',go:()=>circuitOn(s.p,s.n)})),[{t:'Recherche complète : « '+raw+' »',s:'Entrée',go:()=>{show('recherche');$('q').value=raw;search()}}])}
 palItems=res.slice(0,14);palSel=0;pall.replaceChildren(...palItems.map((x,i)=>{const li=el('li');li.setAttribute('role','option');li.setAttribute('aria-selected',i===palSel);li.append(el('span',null,x.t),el('small',null,x.s));li.addEventListener('click',()=>{closePal();x.go()});return li}));
 if(!palItems.length)pall.append(el('li','pal-empty','Rien ne correspond. « @ » pour les projets, « > » pour les actions.'))};
palq.addEventListener('input',()=>palRender());
palq.placeholder='Projet, vue, méthode…  « @ » projets, « > » actions';

// --- adresse : #vue/projet, pour revenir au même endroit et partager un lien
const PVIEWS=['rapport','circuits','ameliorations'];
function syncHash(){const v=views.find(x=>$('v-'+x).classList.contains('on'));const p=v&&viewProj(v);if(!v)return;const h='#'+v+(p&&PVIEWS.includes(v)?'/'+encodeURIComponent(p):'');if(location.hash!==h)history.replaceState(null,'',h)}
const _setTitle=setTitle;setTitle=function(){_setTitle();syncHash()};
const hashIn=()=>{const m=location.hash.slice(1).split('/');if(m[1]&&PVIEWS.includes(m[0])){const p=decodeURIComponent(m[1]);if(ALLP.includes(p)&&p!==PA.get())PA.set(p)}if(views.includes(m[0])&&!$('v-'+m[0]).classList.contains('on'))show(m[0],true)};
addEventListener('popstate',hashIn);

// --- Suivi : un nom de projet ouvre son rapport (et en fait le projet actif)
const rowProject=r=>{const n=r.querySelector('.pn');if(!n)return null;const t=n.textContent.trim();return ALLP.includes(t)&&AR[t]?t:null};
['click','keydown'].forEach(ev=>$('suivi').addEventListener(ev,e=>{if(ev==='keydown'&&e.key!=='Enter')return;const r=e.target.closest('.prow');if(!r||e.target.closest('button,a'))return;const p=rowProject(r);if(!p)return;e.stopPropagation();e.preventDefault();openOn('rapport',p)},true));
new MutationObserver(()=>{document.querySelectorAll('#suivi .prow').forEach(r=>{const p=rowProject(r);if(p&&!r.title)r.title='Ouvrir le rapport de '+p})}).observe($('suivi'),{childList:true,subtree:true});
document.querySelectorAll('#suivi .prow').forEach(r=>{const p=rowProject(r);if(p&&!r.title)r.title='Ouvrir le rapport de '+p});

// --- Circuits : depuis le circuit, aller au rapport ou aux améliorations du même projet
const cbar=$('circ').closest('.bar');const cj=el('span','cjumps');cbar.append(cj);
function circJumps(){const p=$('circ').value;cj.replaceChildren();if(!p)return;const j=jumpBtns(p);[...j.querySelectorAll('.jump')].filter(b=>b.textContent==='Circuit').forEach(b=>b.remove());cj.append(j)}
$('circ').addEventListener('change',circJumps);const _loadCircuit=loadCircuit;loadCircuit=function(){_loadCircuit();circJumps()};circJumps();

// --- Recherche : chaque résultat mène à sa méthode dans le circuit, ou au rapport du projet
function circuitOn(p,name){openOn('circuits',p);const f=$('circframe');let tries=0;
 const go=()=>{try{const w=f.contentWindow;const N=w.eval('D').nodes;const n=N.find(x=>x.p===p&&(x.q===name||x.q.endsWith('.'+name)))||N.find(x=>x.p===p&&x.q.toLowerCase().includes(name.toLowerCase()));if(n){w.focus(n.i);return}}catch(e){}if(++tries<20)setTimeout(go,250)};
 setTimeout(go,400)}
const _render=render;render=function(list,how){_render(list,how);const rows=[...$('results').querySelectorAll('.res')];
 rows.forEach((d,i)=>{const s=list[i]&&list[i].s;if(!s)return;const a=el('div','res-acts');
  if(D.circuits.includes(s.p)){const b=el('button','jump','Voir dans le circuit');b.title='Ouvre le circuit de '+s.p+' sur cette méthode';b.addEventListener('click',()=>circuitOn(s.p,s.n));a.append(b)}
  if(AR[s.p]){const b=el('button','jump','Rapport du projet');b.addEventListener('click',()=>openOn('rapport',s.p));a.append(b)}
  if(a.children.length)d.append(a)})};

// --- Statistiques : une barre de projet ouvre son rapport
function statsLinks(){document.querySelectorAll('#charts svg g').forEach(g=>{if(g.dataset.p)return;const t=g.querySelector('text:not(.v)');if(!t)return;const lab=t.textContent.replace(/…$/,'');
 const p=ALLP.find(x=>x===lab)||(t.textContent.endsWith('…')&&ALLP.find(x=>x.startsWith(lab)));if(!p||!AR[p])return;g.dataset.p=p;g.classList.add('plink');g.setAttribute('tabindex','0');g.setAttribute('role','link');g.setAttribute('aria-label','Rapport de '+p);
 const tt=document.createElementNS('http://www.w3.org/2000/svg','title');tt.textContent='Ouvrir le rapport de '+p;g.prepend(tt);
 g.addEventListener('click',()=>openOn('rapport',p));g.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();openOn('rapport',p)}})})}
statsLinks();new MutationObserver(statsLinks).observe($('charts'),{childList:true,subtree:true});

// --- Suivi : chaque chiffre clé mène à la vue qui le détaille
function kpiLinks(){const T={'projets suivis':'projets','méthodes indexées':'recherche','santé moyenne du hub':'stats','améliorations à faire':'ameliorations'};
 document.querySelectorAll('#suivi .tile').forEach(d=>{if(d.dataset.go)return;const k=Object.keys(T).find(x=>d.textContent.includes(x));if(!k)return;const v=T[k];d.dataset.go=v;d.classList.add('golink');d.tabIndex=0;d.setAttribute('role','link');d.title='Ouvrir '+VTITLE[v];
  const go=()=>{if(v==='ameliorations'){PA.set('');impMax=150;imps()}show(v)};d.addEventListener('click',go);d.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();go()}})})}
kpiLinks();new MutationObserver(kpiLinks).observe($('suivi'),{childList:true,subtree:true});

// --- Recherche au clavier : ↓ depuis le champ, ↑/↓ ou j/k entre les résultats, Entrée = voir dans le circuit
const _render2=render;render=function(list,how){_render2(list,how);$('results').querySelectorAll('.res').forEach(d=>{d.tabIndex=0})};
$('q').addEventListener('keydown',e=>{if(e.key==='ArrowDown'){const r=$('results').querySelector('.res');if(r){e.preventDefault();r.focus()}}});
$('results').addEventListener('keydown',e=>{const d=e.target.closest&&e.target.closest('.res');if(!d||e.target!==d||e.metaKey||e.ctrlKey||e.altKey)return;const rows=[...$('results').querySelectorAll('.res')],i=rows.indexOf(d);
 const go=j=>{if(j<0){$('q').focus();return}const r=rows[Math.min(rows.length-1,j)];r.focus();r.scrollIntoView({block:'nearest'})};
 if(e.key==='ArrowDown'||e.key==='j'){e.preventDefault();go(i+1)}else if(e.key==='ArrowUp'||e.key==='k'){e.preventDefault();go(i-1)}
 else if(e.key==='Enter'){const b=d.querySelector('.res-acts .jump');if(b){e.preventDefault();b.click()}}});
KEYS.splice(5,0,['↓ / ↑','résultats de recherche ; Entrée ouvre la méthode dans son circuit']);

// --- Rapport > Aperçu : la santé du projet et ses pistes, par type, à un clic des Améliorations
const KIND_T={doublon:['doublon à factoriser','doublons à factoriser'],jumeau:['jumeau dans un autre projet','jumeaux dans d\'autres projets'],'découper':['fonction à découper','fonctions à découper'],documenter:['méthode à documenter','méthodes à documenter']};
const kindT=(k,n,c)=>{const t=KIND_T[k];if(!t)return n+' '+k;if(k==='découper'&&c&&n<c.long)return 'Les '+n+' plus longues à découper';return n+' '+t[n>1?1:0]};
const _arOverview=arOverview;arOverview=function(body,a){_arOverview(body,a);const c=(D.cards||[]).find(x=>x.name===a.name);
 const open=D.improvements.filter(x=>x.project===a.name&&!DONE.has(x.id));if(!c&&!open.length)return;
 const s=el('section','ar-card ar-health');s.append(el('h3',null,'Santé et pistes'));
 if(c){const h=health(c);const row=el('div','ah-row');const m=el('div','ah-meter');const i=el('i');i.style.width=h+'%';i.className=h>=70?'ok':h>=45?'mid':'low';m.append(i);
  row.append(el('b','ah-score',h+'/100'),m,el('span','ah-sub',c.doc+' % documenté · '+c.long+' fonction'+(c.long>1?'s':'')+' de plus de 50 lignes'));s.append(row)}
 const by={};open.forEach(x=>by[x.kind]=(by[x.kind]||0)+1);const ks=Object.keys(by).sort((x,y)=>by[y]-by[x]);
 if(ks.length){const l=el('div','ar-qlist');ks.forEach(k=>{const b=el('button','ar-qi');b.append(el('b',null,kindT(k,by[k],c)),el('small',null,'Voir dans Améliorations'));b.addEventListener('click',()=>{PA.set(a.name);$('ip').value=a.name;$('ik').value=k;impMax=150;imps();show('ameliorations')});l.append(b)});s.append(l)}
 else s.append(el('p','ar-hint','Aucune amélioration ouverte pour ce projet.'));
 const q=body.querySelector('.ar-quick');if(q)q.before(s);else body.append(s)};

// --- Téléphone : l'onglet actif de la bande du haut reste visible
const _show4=show;show=function(v,...r){const o=_show4(v,...r);if(matchMedia('(max-width:760px)').matches){const b=document.querySelector('aside nav button[data-v="'+v+'"]')||document.querySelector('aside nav button.on');b&&b.scrollIntoView({inline:'nearest',block:'nearest'})}return o};

// --- Projets en liste : en-têtes de colonnes qui trient (2e clic = ordre inverse), colonnes alignées
const PJ_COLS=[['name','Projet'],['last','Activité'],['methods','Méthodes'],[null,'Doc'],['health','Santé'],[null,'']];
function pjHead(){const h=$('projets').querySelector('.prj-h');if(!h)return;[...h.children].forEach((b,i)=>{const k=PJ_COLS[i][0];if(!k||b.tagName!=='BUTTON')return;const on=pjSort===k;
 const asc=(k==='name')!==pjRev;b.setAttribute('aria-sort',on?(asc?'ascending':'descending'):'none');b.classList.toggle('on',on)})}
function pjFit(){const w=$('projets');const L=[...w.querySelectorAll('.plist .prj .pact')];if(!L.length)return;w.style.setProperty('--pactw','auto');const m=Math.max(...L.map(a=>a.offsetWidth));w.style.setProperty('--pactw',m+'px');const h=w.querySelector('.prj-h');if(h)h.lastChild.style.width=''}
const _projets=projets;projets=function(){_projets();if(pjView!=='liste')return;const w=$('projets');const box=w.querySelector('.plist');if(!box)return;
 const h=el('div','prj prj-h');PJ_COLS.forEach(([k,t])=>{if(!k){h.append(el('span',t==='Doc'?'r':null,t));return}const b=el('button',k==='methods'?'r':null,t);b.title='Trier par '+t.toLowerCase()+' (2e clic : ordre inverse)';
  b.addEventListener('click',()=>{pjRev=pjSort===k?!pjRev:false;pjSort=k;projets()});h.append(b)});box.before(h);pjHead();requestAnimationFrame(pjFit);
 const so=w.querySelector('.hello select');if(so)so.addEventListener('change',()=>{if(pjRev){pjRev=false;projets()}else{pjHead();requestAnimationFrame(pjFit)}});
 const q=w.querySelector('.hello input[type=search]');if(q)q.addEventListener('input',()=>requestAnimationFrame(pjFit))};
addEventListener('resize',()=>{if(pjView==='liste')pjFit()});

// --- Rapport > Vue d'ensemble : sommaire, projets cliquables, longues listes repliées
const _rapport=rapport;rapport=function(){_rapport();if(arSel!==null)return;const d=$('report').querySelector('.md');if(!d)return;
 const hs=[...d.querySelectorAll('h2')];if(hs.length>2){const toc=el('div','md-toc');toc.setAttribute('role','navigation');toc.setAttribute('aria-label','Sur cette page');hs.forEach((h,i)=>{h.id='ov-'+i;const b=el('button','jump',h.textContent);b.addEventListener('click',()=>h.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'start'}));toc.append(b)});const h1=d.querySelector('h1');(h1&&h1.nextElementSibling||d.firstChild).after(toc)}
 d.querySelectorAll('table tr').forEach(tr=>{const c=tr.cells[0];if(!c||c.tagName!=='TD')return;const p=c.textContent.trim();if(!AR[p])return;const b=el('button','md-p',p);b.title='Ouvrir le rapport de '+p;b.addEventListener('click',()=>openOn('rapport',p));c.replaceChildren(b)});
 d.querySelectorAll('td').forEach(td=>{if(/^[\d\s ]+(\(\d+ %\))?$/.test(td.textContent.trim()))td.classList.add('n')});
 d.querySelectorAll('table').forEach(t=>{if(t.rows.length<=12)return;const w=el('div','md-tw');t.before(w);w.append(t)});
 d.querySelectorAll('ul').forEach(ul=>{const L=[...ul.children];if(L.length<=8)return;L.slice(8).forEach(li=>li.hidden=true);const b=el('button','jump','Afficher les '+(L.length-8)+' autres');b.addEventListener('click',()=>{L.forEach(li=>li.hidden=false);b.remove()});ul.after(b)})};

// --- Rapport et Circuits : n / p pour passer au projet suivant ou précédent
function stepProj(d){const v=views.find(x=>$('v-'+x).classList.contains('on'));let L,cur;
 if(v==='rapport'){L=arProjects().map(a=>a.name);cur=arSel}
 else if(v==='circuits'){L=[...$('circ').options].map(o=>o.value).filter(Boolean);cur=$('circ').value}else return false;
 if(!L.length)return false;const i=L.indexOf(cur);const j=(i<0?0:i+d+L.length)%L.length,p=L[j];openOn(v,p);toast(p+' · '+(v==='rapport'?'rapport ':'circuit ')+(j+1)+' sur '+L.length);return true}
document.addEventListener('keydown',e=>{if(e.metaKey||e.ctrlKey||e.altKey||(e.target.matches&&e.target.matches('input,select,textarea')))return;if((e.key==='n'||e.key==='p')&&stepProj(e.key==='n'?1:-1))e.preventDefault()});
KEYS.splice(KEYS.findIndex(k=>k[0]==='Échap'),0,['n / p','projet suivant, précédent (Rapport, Circuits)']);

// --- Projets : toute la carte (ou la ligne) ouvre le rapport du projet ; les boutons gardent leur rôle
function pjOpen(n){openOn(AR[n]?'rapport':'circuits',n)}
function pjTab(){$('projets').querySelectorAll('.pcard[data-name],.plist .prj[data-name]').forEach(k=>{k.tabIndex=0;k.title=(AR[k.dataset.name]?'Ouvrir le rapport de ':'Ouvrir le circuit de ')+k.dataset.name})}
$('projets').addEventListener('click',e=>{if(e.target.closest('button,a,input,select,label'))return;const k=e.target.closest('.pcard[data-name],.plist .prj[data-name]');if(k&&!getSelection().toString())pjOpen(k.dataset.name)});
$('projets').addEventListener('keydown',e=>{if(e.key!=='Enter')return;const k=e.target.closest&&e.target.closest('.pcard[data-name],.plist .prj[data-name]');if(k&&e.target===k){e.preventDefault();pjOpen(k.dataset.name)}});
new MutationObserver(()=>pjTab()).observe($('projets'),{childList:true,subtree:true});

// --- Rapport > Routes : le gestionnaire s'ouvre dans le circuit du projet
const _arRoutes=arRoutes;arRoutes=function(main,a){_arRoutes(main,a);const tb=main.querySelector('.ar-tbl tbody');if(!tb)return;
 const mark=()=>tb.querySelectorAll('tr').forEach(tr=>{const td=tr.cells[2];if(!td||td.classList.contains('golink'))return;const h=td.textContent.replace(/\s*\(.*\)$/,'').trim();if(!h)return;td.classList.add('golink');td.tabIndex=0;td.title='Ouvrir '+h+' dans le circuit';td.dataset.h=h});
 mark();new MutationObserver(mark).observe(tb,{childList:true});
 const go=td=>circuitOn(a.name,td.dataset.h);tb.addEventListener('click',e=>{const td=e.target.closest('td.golink');if(td)go(td)});tb.addEventListener('keydown',e=>{const td=e.target.closest&&e.target.closest('td.golink');if(td&&e.key==='Enter'){e.preventDefault();go(td)}})};

$('report').addEventListener('mouseover',e=>{const c=e.target.closest&&e.target.closest('code.ar-f');if(c&&!c.title)c.title=c.textContent});

// --- Circuits : boutons précédent / suivant à côté du choix du projet
{const sel=$('circ');const mk=(t,d,lab)=>{const b=el('button','jump cstep',t);b.title=lab;b.setAttribute('aria-label',lab);b.addEventListener('click',()=>stepProj(d));return b};
 sel.after(mk('›',1,'Projet suivant (n)'));sel.before(mk('‹',-1,'Projet précédent (p)'))}

// --- Statistiques : les chiffres du haut mènent à la vue qui les détaille
function statTiles(){const T={'projets':['projets'],'méthodes':['recherche'],'documentées':['ameliorations','documenter'],'plus de 50 lignes':['ameliorations','découper']};
 $('tiles').querySelectorAll(':scope>div').forEach(d=>{if(d.classList.contains('golink'))return;const k=(d.querySelector('span')||{}).textContent;const go=T[k];if(!go)return;
  d.classList.add('golink');d.tabIndex=0;d.setAttribute('role','link');d.title=go[1]?'Voir les améliorations « '+go[1]+' »':'Ouvrir '+VTITLE[go[0]];
  const f=()=>{if(go[1]){PA.set('');$('ip').value='';$('ik').value=go[1];impMax=150;imps()}show(go[0])};d.addEventListener('click',f);d.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();f()}})})}
statTiles();new MutationObserver(statTiles).observe($('tiles'),{childList:true});

// --- Clavier : lien d'évitement vers le contenu de la vue ouverte
{const m=document.querySelector('main');m.id=m.id||'contenu';m.tabIndex=-1;const a=el('a','skip','Aller au contenu');a.href='#';a.addEventListener('click',e=>{e.preventDefault();const v=document.querySelector('main section.on');const f=v&&v.querySelector('input,select,button,[tabindex="0"],a[href]');(f||m).focus()});document.body.prepend(a)}

// --- Démarrage : l'adresse (#vue/projet) est lue en dernier, une fois tous les ajouts en place
hashIn();
{const on=v=>$('v-'+v).classList.contains('on');if(on('rapport'))rapport();if(on('projets'))projets();if(on('ameliorations'))imps()}
setTitle();
