"""Génère des pages HTML autonomes avec le graphe interactif.

Trois vues dans la même page :
  - Entre projets : un neurone par projet, l'épaisseur des liens = nombre de connexions sémantiques.
  - Connexions inter-projets : seulement les méthodes reliées à un autre projet.
  - Circuit d'un projet : toutes les méthodes d'un projet, colorées par sous-système
    (communautés graphify si disponibles, sinon par fichier), avec appels et liens sémantiques.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

from .index import Index

TEMPLATE = r"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>__TITLE__</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<script>__VIS__</script>
<script>if(/[?&]theme=glass/.test(location.search))document.documentElement.dataset.theme='glass';try{if(localStorage.getItem('twincode-panel')==='mini')document.documentElement.classList.add('pmini')}catch(e){}</script>
<style>
:root{--bg:#f6f4ef;--ink:#1d1c1a;--mute:#6b6860;--line:#dcd8ce;--card:#fffdf8;--accent:#c2410c}
@media (prefers-color-scheme:dark){:root{--bg:#161514;--ink:#ece8df;--mute:#9a958a;--line:#2d2b28;--card:#1e1d1b;--accent:#f97316}}
*{box-sizing:border-box}body{margin:0;font:14px/1.45 ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;background:var(--bg);color:var(--ink);display:grid;grid-template-columns:1fr var(--pw,380px);height:100vh;transition:grid-template-columns .3s cubic-bezier(.32,.72,0,1)}
#net{height:100vh}aside{border-left:1px solid var(--line);background:var(--card);display:flex;flex-direction:column;min-width:0}
header{padding:16px;border-bottom:1px solid var(--line)}h1{font-size:15px;margin:0 0 10px}
.tabs{display:flex;gap:4px;background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:3px}
.tabs button{flex:1;border:0;background:transparent;color:var(--mute);font:inherit;font-size:12.5px;padding:6px 4px;border-radius:6px;cursor:pointer}
.tabs button[aria-pressed=true]{background:var(--card);color:var(--ink);box-shadow:0 1px 2px rgba(0,0,0,.08)}
.tabs button:focus-visible,input:focus-visible,select:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
label{display:block;font-size:12px;color:var(--mute);margin:10px 0 4px}
input,select{width:100%;padding:8px 10px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink);font:inherit}
.row{display:flex;gap:12px;margin-top:10px;font-size:13px;flex-wrap:wrap}.row label{display:flex;gap:6px;align-items:center;margin:0;color:var(--ink)}
.row input{width:auto}.row button{flex:1;padding:7px 10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink);font:inherit;font-size:12.5px;cursor:pointer}.row button:hover{border-color:var(--accent)}.row button:focus-visible{outline:2px solid var(--accent)}#detail{padding:16px;overflow:auto;flex:1}
#detail h2{font-size:14px;margin:0 0 4px;word-break:break-all}#detail h3{font-size:13px;margin:14px 0 4px}.meta{color:var(--mute);font-size:12px;margin-bottom:10px}
pre{background:var(--bg);border:1px solid var(--line);border-radius:6px;padding:10px;overflow:auto;font-size:12px;max-height:40vh}
ul{padding-left:18px;margin:6px 0}li{margin:2px 0;cursor:pointer}li:hover{text-decoration:underline}
#legend{display:flex;flex-wrap:wrap;gap:6px 12px;font-size:12px;margin-top:10px;max-height:90px;overflow:auto}#legend>span{display:inline-flex;align-items:center;max-width:100%;min-width:0}#legend .lt{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}#legend .dot{flex:none}.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px}
#hint{font-size:12px;color:var(--mute);margin:8px 0 0}
[data-theme=glass]{--bg:#f2f2ee;--card:#ffffff;--line:#e4e4df;--accent:#3451c7;--ink:#17191e;--mute:#5c6270}
@media (prefers-color-scheme:dark){[data-theme=glass]{--bg:#111214;--card:#191a1e;--line:#2a2c32;--accent:#8ea4ff;--ink:#e8e9ed;--mute:#9a9fab}}
[data-theme=glass] body{background:var(--bg)}
[data-theme=glass] aside{border-left:1px solid var(--line);background:var(--card)}
[data-theme=glass] .tabs{background:var(--bg);border:1px solid var(--line);border-radius:6px}[data-theme=glass] .tabs button{border-radius:4px}
[data-theme=glass] input,[data-theme=glass] select,[data-theme=glass] pre{background:var(--bg);border-radius:6px}
@media (max-width:800px){body{grid-template-columns:1fr;grid-template-rows:55vh 45vh}#net{height:55vh}aside{border-left:0;border-top:1px solid var(--line)}}

/* Panneau rétractable : il glisse par-dessus le graphe au survol */
html.pmini{--pw:0px}body{overflow:hidden}header{position:relative}h1{padding-right:34px}
.ptog{position:absolute;top:11px;right:10px;width:28px;height:28px;display:grid;place-items:center;border:0;border-radius:8px;background:transparent;color:var(--mute);cursor:pointer;transition:background .15s,color .15s}
.ptog:hover{background:rgba(127,127,160,.14);color:var(--ink)}.ptog:focus-visible,#popen:focus-visible{outline:2px solid var(--accent)}
.ptog svg{transition:transform .3s cubic-bezier(.32,.72,0,1)}html.pmini .ptog svg{transform:rotate(180deg)}
#popen{position:fixed;top:14px;right:14px;z-index:4;display:flex;align-items:center;gap:8px;padding:8px 12px;border:1px solid var(--line);border-radius:6px;background:var(--card);color:var(--ink);font:500 12.5px/1 ui-sans-serif,system-ui,-apple-system,sans-serif;cursor:pointer;box-shadow:0 1px 2px rgba(0,0,0,.06);opacity:0;visibility:hidden;transform:translateX(12px);transition:opacity .2s,transform .3s cubic-bezier(.32,.72,0,1),visibility .2s}
html.pmini #popen{opacity:1;visibility:visible;transform:none;transition-delay:.12s}
#pedge{position:fixed;top:0;right:0;width:14px;height:100vh;z-index:3;display:none}html.pmini #pedge{display:block}
aside{transition:transform .32s cubic-bezier(.32,.72,0,1),box-shadow .3s,opacity .25s}
html.pmini aside{position:fixed;top:0;right:0;width:380px;height:100vh;z-index:5;transform:translateX(calc(100% + 24px));opacity:.6}
html.pmini aside.peek{transform:none;opacity:1;box-shadow:-8px 0 24px -12px rgba(20,24,40,.18)}
html.pmini:not([data-theme=glass]) aside{background:var(--card)}
@media (max-width:800px){html.pmini{--pw:auto}html.pmini aside{position:static;transform:none;width:auto;opacity:1}.ptog,#popen{display:none}}
@media (prefers-reduced-motion:reduce){body,aside,.ptog svg,#popen{transition:none!important}}
__VERRE_CSS__</style></head><body>
<div id="net" role="img" aria-label="Graphe des connexions entre méthodes"></div>
<div id="pedge"></div><button id="popen" type="button" aria-controls="panel"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 6h10M18 6h2M4 12h4M12 12h8M4 18h12M20 18h0"/><circle cx="16" cy="6" r="2"/><circle cx="10" cy="12" r="2"/><circle cx="18" cy="18" r="2"/></svg>Réglages</button>
<aside id="panel"><header><button class="ptog" id="ptog" type="button" aria-controls="panel" aria-expanded="true" title="Réduire le panneau ( ] )"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m13 17 5-5-5-5M6 17l5-5-5-5"/></svg></button><h1>__HEAD__</h1>
<div class="tabs" role="group" aria-label="Vue">
<button data-mode="overview">Entre projets</button><button data-mode="cross">Connexions inter-projets</button><button data-mode="circuit">Circuit d'un projet</button></div>
<p id="hint"></p>
<div id="projbox"><label for="proj">Projet</label><select id="proj"></select></div>
<label for="q">Chercher une méthode</label><input id="q" placeholder="ex. embed, patient, login">
<div class="row" id="toggles"><label><input type="checkbox" id="sem" checked>Liens sémantiques</label><label><input type="checkbox" id="call" checked>Appels</label></div>
<label for="thr">Similarité minimale : <span id="thrv"></span></label><input type="range" id="thr" min="0.5" max="1" step="0.01">
<div class="row"><button id="relayout" type="button">Réorganiser</button><button id="refit" type="button">Recentrer</button></div>
<div id="legend"></div></header>
<div id="detail"></div></aside>
<script>
const D=__DATA__;const START=__START__;
const PALETTE=["#d1495b","#00798c","#edae49","#30638e","#6a4c93","#2a9d8f","#e76f51","#8ab17d","#b5838d","#3d405b","#f28482","#457b9d"];
const projects=[...new Set(D.nodes.map(n=>n.p))];const pcol=p=>PALETTE[projects.indexOf(p)%PALETTE.length];
const ink=getComputedStyle(document.body).color;
const $=id=>document.getElementById(id);const sel=$('proj'),leg=$('legend'),det=$('detail'),thr=$('thr');
projects.forEach(p=>{const o=document.createElement('option');o.value=p;o.textContent=p;sel.append(o)});
const minW=Math.min(...D.sem.map(e=>e[2]),0.75);thr.value=Math.max(0.5,Math.floor(minW*100)/100);$('thrv').textContent=thr.value;
let mode=START.mode||'overview';if(START.project)sel.value=START.project;
const nodes=new vis.DataSet(),edges=new vis.DataSet();
const net=new vis.Network($('net'),{nodes,edges},{layout:{randomSeed:7,improvedLayout:false},physics:{enabled:false},edges:{smooth:{type:'continuous'}},interaction:{hover:true,keyboard:true,tooltipDelay:120}});
function legend(items){leg.replaceChildren();items.forEach(([label,c])=>{const s=document.createElement('span');const d=document.createElement('i');d.className='dot';d.style.background=c;const parts=String(label).split('/');const short=parts.length>2?'…/'+parts.slice(-2).join('/'):label;const t=document.createElement('span');t.className='lt';t.textContent=short;s.title=label;s.append(d,t);leg.append(s)})}
function neuron(n,c){return{id:n.i,label:n.n,title:n.q+' · '+n.p+(n.g?' · '+n.g:''),color:{background:c,border:c,highlight:{background:c,border:ink}},shape:n.k==='class'?'box':'dot',size:6+Math.min(14,Math.sqrt(n.l)),font:{color:ink,size:11}}}
function render(){
 document.querySelectorAll('.tabs button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.mode===mode));
 $('projbox').style.display=mode==='circuit'?'':'none';$('toggles').style.display=mode==='overview'?'none':'';
 const t=+thr.value;nodes.clear();edges.clear();
 if(mode==='overview'){
  $('hint').textContent="Chaque neurone est un projet. Plus le lien est épais, plus les deux projets partagent de méthodes proches. Clique sur un lien pour voir les paires.";
  const count={},pairs={};D.nodes.forEach(n=>count[n.p]=(count[n.p]||0)+1);
  D.sem.forEach(([a,b,w])=>{if(w<t)return;const pa=D.nodes[a].p,pb=D.nodes[b].p;if(pa===pb)return;const k=[pa,pb].sort().join('|');(pairs[k]=pairs[k]||[]).push([a,b,w])});
  nodes.add(projects.map(p=>({id:'P:'+p,label:p+'\n'+count[p]+' méthodes',shape:'dot',size:18+Math.sqrt(count[p])*3,color:{background:pcol(p),border:pcol(p)},font:{color:ink,size:14,multi:false}})));
  edges.add(Object.entries(pairs).map(([k,l])=>{const[a,b]=k.split('|');return{id:'E:'+k,from:'P:'+a,to:'P:'+b,width:1+Math.log2(1+l.length)*2,label:String(l.length),font:{color:ink,strokeWidth:0,size:12},color:{color:'#c2410c',opacity:.6},pairs:l}}));
  legend(projects.map(p=>[p,pcol(p)]));
  overviewDetail(pairs);
 }else if(mode==='cross'){
  $('hint').textContent="Seulement les méthodes qui ont un jumeau dans un autre projet. Couleur = projet.";
  const es=D.sem.filter(([a,b,w])=>w>=t&&D.nodes[a].p!==D.nodes[b].p);const ids=new Set(es.flatMap(e=>[e[0],e[1]]));
  nodes.add([...ids].map(i=>neuron(D.nodes[i],pcol(D.nodes[i].p))));
  if($('sem').checked)edges.add(es.map(([a,b,w],k)=>({id:'s'+k,from:a,to:b,dashes:true,color:{color:'#c2410c',opacity:.6},width:1+4*(w-.5),title:'similarité '+w.toFixed(2)})));
  if($('call').checked)edges.add(D.calls.filter(([a,b])=>ids.has(a)&&ids.has(b)).map(([a,b],k)=>({id:'c'+k,from:a,to:b,arrows:'to',color:{color:'#8a857a',opacity:.6}})));
  legend(projects.map(p=>[p,pcol(p)]));
  intro(ids.size+" méthodes reliées à un autre projet. Clique sur un neurone pour voir son code et ses jumeaux.");
 }else{
  const p=sel.value||projects[0];
  $('hint').textContent="Le circuit de "+p+" : couleur = sous-système"+(D.hasCommunities?" détecté par graphify":" (fichier)")+". Traits pleins = appels, pointillés = liens sémantiques.";
  const mine=D.nodes.filter(n=>n.p===p);const ids=new Set(mine.map(n=>n.i));
  const groups=[...new Set(mine.map(n=>n.g||n.f))];const gcol=g=>PALETTE[groups.indexOf(g)%PALETTE.length];
  nodes.add(mine.map(n=>neuron(n,gcol(n.g||n.f))));
  if($('call').checked)edges.add(D.calls.filter(([a,b])=>ids.has(a)&&ids.has(b)).map(([a,b],k)=>({id:'c'+k,from:a,to:b,arrows:'to',color:{color:'#8a857a',opacity:.7}})));
  if($('sem').checked)edges.add(D.sem.filter(([a,b,w])=>w>=t&&ids.has(a)&&ids.has(b)).map(([a,b,w],k)=>({id:'s'+k,from:a,to:b,dashes:true,color:{color:'#a8a296',opacity:.6},width:1+3*(w-.5)})));
  legend(groups.slice(0,24).map(g=>[g,gcol(g)]));
  intro(mine.length+" méthodes dans "+groups.length+" sous-systèmes. Clique sur un neurone pour voir son code, ses appels et ses connexions vers tes autres projets.");
 }
 settle();
}
// Les neurones se placent une fois (calcul hors écran), puis la physique s'arrête : plus rien ne bouge tout seul.
// Tu peux déplacer un neurone à la main ; « Réorganiser » relance le placement.
let HUGE=false;
function settle(){const n=nodes.length,big=n>300,huge=n>900;
 if(huge){// gros graphe : paquets par sous-système (ou projet) rangés sans chevauchement, liens cachés sauf autour du neurone choisi
  nodes.remove(nodes.getIds({filter:x=>String(x.id).startsWith('G:')}));
  const byI={};D.nodes.forEach(m=>byI[m.i]=m);const grp={};nodes.forEach(x=>{const m=byI[x.id];if(!m)return;const k=mode==='circuit'?(m.g||m.f):m.p;(grp[k]=grp[k]||[]).push(x.id)});
  const G=Object.entries(grp).sort((a,b)=>b[1].length-a[1].length);let area=0;
  const C=G.map(([name,ids],gi)=>{const r=11*Math.sqrt(ids.length)+18;const R=gi?Math.sqrt(area/Math.PI)*1.1+r:0;area+=Math.PI*(r*1.3)**2;const a=gi*2.399963;return {name,ids,r,x:Math.cos(a)*R,y:Math.sin(a)*R}});
  for(let it=0;it<120;it++){let moved=false;for(let a=0;a<C.length;a++)for(let b=a+1;b<C.length;b++){const A=C[a],B=C[b];let dx=B.x-A.x,dy=B.y-A.y;const d=Math.hypot(dx,dy)||1e-3,min=A.r+B.r+60;if(d<min){moved=true;const push=(min-d)/2;dx/=d;dy/=d;const wa=B.r/(A.r+B.r),wb=A.r/(A.r+B.r);A.x-=dx*push*2*wa;A.y-=dy*push*2*wa;B.x+=dx*push*2*wb;B.y+=dy*push*2*wb}}if(!moved)break}
  const dark=matchMedia('(prefers-color-scheme: dark)').matches,halo=dark?'rgba(18,20,28,.9)':'rgba(255,255,255,.9)';const upd=[],labels=[];const lmin=(C[Math.min(C.length,30)-1]||{ids:[]}).ids.length;
  C.forEach((g,gi)=>{g.ids.forEach((id,j)=>{const t=j*2.399963,d=11*Math.sqrt(j);upd.push({id,x:g.x+Math.cos(t)*d,y:g.y+Math.sin(t)*d,label:''})});
   if(g.ids.length>=Math.max(6,lmin)&&gi<30)labels.push({id:'G:'+gi,label:String(g.name).split('/').pop().slice(0,24),shape:'text',x:g.x,y:g.y-g.r-22,font:{size:Math.min(64,26+2.2*Math.sqrt(g.ids.length)),color:ink,strokeWidth:8,strokeColor:halo,bold:true},physics:false,chosen:false})});
  nodes.update(upd);nodes.add(labels);edges.update(edges.get().map(e=>({id:e.id,hidden:true})));HUGE=true;
  const tip=' Gros graphe : les liens sont cachés, clique sur un neurone pour voir les siens.';if(!$('hint').textContent.includes(tip.trim()))$('hint').textContent+=tip;
  net.setOptions({physics:{enabled:false}});setTimeout(()=>net.fit({animation:false}),30);return}
 HUGE=false;
 net.setOptions({physics:{enabled:true,solver:'forceAtlas2Based',forceAtlas2Based:{gravitationalConstant:mode==='overview'?-140:-45,centralGravity:mode==='overview'?.02:.012,springLength:mode==='overview'?220:80,springConstant:.06,damping:.7,avoidOverlap:.6},
  stabilization:{enabled:true,iterations:big?160:500,updateInterval:50,fit:true},minVelocity:1.2,maxVelocity:40}});
 let fitted=false;const fitNow=()=>{if(fitted)return;fitted=true;net.setOptions({physics:{enabled:false}});net.fit({animation:false});const sc=net.getScale();if(sc>1.3)net.moveTo({scale:1.3,animation:false})};
 net.once('stabilizationIterationsDone',fitNow);
 net.stabilize(big?160:500);setTimeout(fitNow,1200);
}
$('relayout').addEventListener('click',settle);$('refit').addEventListener('click',()=>net.fit({animation:{duration:350}}));
function intro(t){det.replaceChildren();const p=document.createElement('p');p.className='meta';p.textContent=t;det.append(p)}
function overviewDetail(pairs){det.replaceChildren();const h=document.createElement('h2');h.textContent='Projets les plus connectés';det.append(h);
 const u=document.createElement('ul');Object.entries(pairs).sort((a,b)=>b[1].length-a[1].length).forEach(([k,l])=>{const x=document.createElement('li');x.textContent=k.replace('|',' ↔ ')+' : '+l.length+' connexions';x.addEventListener('click',()=>showPairs(k,l));u.append(x)});det.append(u);
 if(!u.children.length)intro("Aucune connexion entre projets au-dessus de ce seuil. Baisse la similarité minimale.")}
function showPairs(k,l){det.replaceChildren();const h=document.createElement('h2');h.textContent=k.replace('|',' ↔ ');det.append(h);
 const u=document.createElement('ul');l.sort((a,b)=>b[2]-a[2]).slice(0,80).forEach(([a,b,w])=>{const x=document.createElement('li');x.textContent=w.toFixed(2)+' · '+D.nodes[a].q+' ↔ '+D.nodes[b].q;x.addEventListener('click',()=>{mode='cross';render();focus(a)});u.append(x)});det.append(u)}
function li(i,extra){const l=document.createElement('li');l.textContent=D.nodes[i].q+' · '+D.nodes[i].p+(extra||'');l.addEventListener('click',()=>focus(i));return l}
function revealEdges(id){if(!HUGE)return;const k=new Set(id==null?[]:net.getConnectedEdges(id));edges.update(edges.get().map(x=>({id:x.id,hidden:!k.has(x.id)})))}
function focus(i){if(!nodes.get(i)){mode='circuit';sel.value=D.nodes[i].p;render()}net.selectNodes([i]);revealEdges(i);net.focus(i,{scale:1.2,animation:true});show(i)}
function section(title,ids,fmt){if(!ids.length)return;const h=document.createElement('h3');h.textContent=title;const u=document.createElement('ul');ids.forEach(x=>u.append(fmt(x)));det.append(h,u)}
function show(i){const n=D.nodes[i];det.replaceChildren();const h=document.createElement('h2');h.textContent=n.q;const m=document.createElement('div');m.className='meta';m.textContent=n.p+' · '+n.f+':'+n.s+' · '+n.l+' lignes · '+n.lang+(n.g?' · '+n.g:'');
 const pre=document.createElement('pre');pre.textContent=n.c;det.append(h,m);if(n.d){const d=document.createElement('p');d.textContent=n.d;det.append(d)}det.append(pre);
 section('Appelle',D.calls.filter(e=>e[0]===i).map(e=>e[1]),x=>li(x));
 section('Appelée par',D.calls.filter(e=>e[1]===i).map(e=>e[0]),x=>li(x));
 const sem=D.sem.filter(e=>e[0]===i||e[1]===i).sort((a,b)=>b[2]-a[2]).map(e=>[e[0]===i?e[1]:e[0],e[2]]);
 section('Jumeaux dans tes autres projets',sem.filter(([x])=>D.nodes[x].p!==n.p),([x,w])=>li(x,' · '+w.toFixed(2)));
 section('Proches dans ce projet',sem.filter(([x])=>D.nodes[x].p===n.p),([x,w])=>li(x,' · '+w.toFixed(2)));}
net.on('click',e=>{revealEdges(e.nodes.length&&!String(e.nodes[0]).startsWith('G:')?e.nodes[0]:null);
 if(e.nodes.length&&String(e.nodes[0]).startsWith('G:'))return;
 if(e.nodes.length){const id=e.nodes[0];if(typeof id==='string'&&id.startsWith('P:')){const pp=id.slice(2);try{if(window.top!==window&&window.top.openOn){window.top.openOn('circuits',pp);return}}catch(x){}mode='circuit';sel.value=pp;render()}else show(id)}
 else if(e.edges.length&&mode==='overview'){const ed=edges.get(e.edges[0]);if(ed&&ed.pairs)showPairs(ed.id.slice(2),ed.pairs)}});
document.querySelectorAll('.tabs button').forEach(b=>b.addEventListener('click',()=>{mode=b.dataset.mode;render()}));
['sem','call','proj'].forEach(id=>$(id).addEventListener('change',render));
thr.addEventListener('input',()=>{$('thrv').textContent=thr.value});thr.addEventListener('change',render);
$('q').addEventListener('input',e=>{const q=e.target.value.toLowerCase();if(q.length<2)return;const pool=D.nodes.filter(n=>n.q.toLowerCase().includes(q));const hit=pool.find(n=>nodes.get(n.i))||pool[0];if(hit)focus(hit.i)});
render();
// dans l'onglet Circuits de l'app, le projet se choisit dans la barre du haut : pas de second sélecteur
try{if(window.top!==window&&/\/circuits\//.test(location.pathname))$('projbox').hidden=true}catch(e){}
// survol d'un neurone : lui et ses voisins restent nets, le reste s'efface ; on quitte, tout revient
let dimT,dimmed=false;function dim(id){if(HUGE||nodes.length>800||(id==null&&!dimmed))return;dimmed=id!=null;
 const keep=new Set(id==null?[]:[id,...net.getConnectedNodes(id)]),ke=new Set(id==null?[]:net.getConnectedEdges(id));
 nodes.update(nodes.getIds().map(n=>({id:n,opacity:id==null||keep.has(n)||String(n).startsWith('G:')?1:.15})));
 edges.update(edges.get().map(e=>{const op=e._op!=null?e._op:((e.color&&e.color.opacity)!=null?e.color.opacity:.6);return {id:e.id,_op:op,color:Object.assign({},e.color,{opacity:id==null?op:ke.has(e.id)?1:.04})}}))}
net.on('hoverNode',e=>{clearTimeout(dimT);dimT=setTimeout(()=>dim(e.node),70)});net.on('blurNode',()=>{clearTimeout(dimT);dimT=setTimeout(()=>dim(null),90)});
net.on('dragStart',()=>{clearTimeout(dimT);dim(null)});

// Panneau rétractable
(()=>{const R=document.documentElement,P=$('panel'),T=$('ptog'),O=$('popen'),E=$('pedge'),mini=()=>R.classList.contains('pmini');
 let rt;const refit=()=>{clearTimeout(rt);rt=setTimeout(()=>{try{net.setSize('100%','100%');net.redraw();net.fit({animation:{duration:300,easingFunction:'easeOutQuad'}})}catch(e){}},160)};
 // la place du graphe change (panneau, barre de gauche, fenêtre) : on recadre une fois l'animation finie
 if(window.ResizeObserver)new ResizeObserver(refit).observe($('net'));else addEventListener('resize',refit);
 const set=m=>{R.classList.toggle('pmini',m);P.classList.remove('peek');T.setAttribute('aria-expanded',String(!m));T.title=(m?'Épingler le panneau':'Réduire le panneau')+' ( ] )';try{localStorage.setItem('twincode-panel',m?'mini':'full')}catch(e){}refit()};
 T.setAttribute('aria-expanded',String(!mini()));if(mini())T.title='Épingler le panneau ( ] )';
 let tIn,tOut;const peek=on=>{clearTimeout(tIn);clearTimeout(tOut);if(!mini())return;if(on)tIn=setTimeout(()=>P.classList.add('peek'),90);else tOut=setTimeout(()=>P.classList.remove('peek'),260)};
 [O,E,P].forEach(x=>{x.addEventListener('mouseenter',()=>peek(true));x.addEventListener('mouseleave',()=>peek(false))});
 P.addEventListener('focusin',()=>{if(mini())P.classList.add('peek')});
 O.addEventListener('click',()=>set(false));T.addEventListener('click',()=>set(!mini()));
 document.addEventListener('keydown',e=>{if(e.key!==']'||e.metaKey||e.ctrlKey||e.altKey||(e.target.matches&&e.target.matches('input,select,textarea')))return;e.preventDefault();set(!mini())});
})();
__VERRE_JS__
</script></body></html>"""


def render(ix: Index, include_refs=False, max_code=2500, mode="overview", project=None) -> str:
    keep = [i for i, s in enumerate(ix.symbols) if include_refs or not s.get("reference")]
    if project:  # page de circuit : le projet + ses voisins directs, pas tout le hub
        mine = {i for i in keep if ix.symbols[i]["project"] == project}
        near = {b if a in mine else a for a, b, _ in ix.edges["semantic"] if (a in mine) != (b in mine)}
        keep = [i for i in keep if i in mine or i in near]
    pos = {old: new for new, old in enumerate(keep)}
    nodes = []
    for new, old in enumerate(keep):
        s = ix.symbols[old]
        nodes.append({"i": new, "n": s["name"], "q": s["qualname"], "p": s["project"], "f": s["file"],
                      "s": s["start"], "l": s["lines"], "k": s["kind"], "lang": s["lang"],
                      "g": s.get("community", ""), "d": s["doc"][:300], "c": s["code"][:max_code]})
    calls = [[pos[a], pos[b]] for a, b in ix.edges["calls"] if a in pos and b in pos]
    sem = [[pos[a], pos[b], w] for a, b, w in ix.edges["semantic"] if a in pos and b in pos]
    data = {"nodes": nodes, "calls": calls, "sem": sem,
            "hasCommunities": any(n["g"] for n in nodes)}
    title = f"TwinCode · circuit de {project}" if project else "TwinCode · graphe de tes projets"
    nm, npj = len(nodes), len({n["p"] for n in nodes})
    pl = lambda n, w: f"{n:,} {w}{'s' if n > 1 else ''}".replace(",", "\u202f")
    if project:  # la page montre le projet et ses voisins : le dire, pour ne pas confondre avec le hub entier
        own_all = [n for n in nodes if n["p"] == project]
        own = sum(1 for n in own_all if n.get("k") != "class")
        cl = len(own_all) - own
        k, m = nm - len(own_all), npj - 1
        head = f"{project} · {pl(own, 'méthode')}" + (f" et {pl(cl, 'classe')}" if cl else "") \
            + (f", {pl(k, 'voisine')} dans {pl(m, 'autre projet').replace('autre projets', 'autres projets')}" if m else "")
    else:
        nf = sum(1 for n in nodes if n.get("k") != "class")
        head = f"TwinCode · {pl(nf, 'méthode')}" + (f" et {pl(nm - nf, 'classe')}" if nm > nf else "") + f", {pl(npj, 'projet')}"
    js = lambda o: json.dumps(o, ensure_ascii=False).replace("</", "<\\/")
    return (TEMPLATE.replace("__DATA__", js(data)).replace("__START__", js({"mode": mode, "project": project}))
            .replace("__HEAD__", html.escape(head))
            .replace("__TITLE__", title)
            .replace("__VERRE_CSS__", (Path(__file__).parent / "assets" / "verre.css").read_text())
            .replace("__VERRE_JS__", (Path(__file__).parent / "assets" / "verre.js").read_text())
            .replace("__VIS__", (Path(__file__).parent / "vendor" / "vis-network.min.js").read_text()))
