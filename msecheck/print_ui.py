"""Print cards: visual spoiler + proxy sheets built from the person's own Magic Set Editor pictures."""

CSS = r"""
.printbtn{--c:#2dd4bf;display:inline-flex;align-items:center;padding:.3rem .8rem;border-radius:99px;font-size:12.5px;font-weight:650;color:var(--c);border:1px solid color-mix(in srgb,var(--c) 58%,transparent);background:color-mix(in srgb,var(--c) 13%,transparent);box-shadow:none;backdrop-filter:none}
:root[data-theme=light] .printbtn{--c:#0d8a78}
.printbtn::before{content:'';width:8px;height:8px;border-radius:50%;background:currentColor;opacity:.9;margin-right:.45rem}
.printbtn:hover{border-color:var(--c);background:color-mix(in srgb,var(--c) 20%,transparent);filter:none}.printbtn:focus,.printbtn:focus-visible{outline:none}.printbtn.on{color:var(--fg);border-color:var(--c);background:color-mix(in srgb,var(--c) 26%,transparent)}
#printpanel{--c:#2dd4bf}:root[data-theme=light] #printpanel{--c:#0d8a78}
#printpanel .dhead .dt{font-size:19px}
.prbar{display:flex;flex-wrap:wrap;gap:.6rem 1rem;align-items:center;margin:.6rem 0}
.prbar input[type=search],.prbar select,.prset select{padding:.35rem .6rem;border-radius:10px;border:1px solid var(--bd2);background:var(--inset);color:var(--fg);font-size:13px}
.prbar label{font-size:13px;color:var(--mut);display:inline-flex;gap:.35rem;align-items:center}
.prbtn{padding:.3rem .85rem;border-radius:99px;border:1px solid var(--bd2);background:var(--glass);color:var(--fg);cursor:pointer;font-size:12.5px;box-shadow:none}.prbtn:hover{border-color:var(--c)}.prask .prbtn,.prbottom .prbtn{--c:#2dd4bf}:root[data-theme=light] .prask,:root[data-theme=light] .prbottom{--c:#0d8a78}
.prbtn.pri,#printpanel .prbtn.pri,.prask .prbtn.pri{border-color:var(--c)!important;background:var(--c)!important;color:#04201c!important;font-weight:700}.prbtn[disabled]{opacity:.45;cursor:default}
.prgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:16px 14px;margin:.6rem 0 1rem}
.prt{display:flex;flex-direction:column;gap:.35rem;border-radius:12px;padding:.3rem;border:1px solid transparent;transition:border-color .12s,background .12s}
.prt.on{border-color:color-mix(in srgb,var(--c) 70%,transparent);background:color-mix(in srgb,var(--c) 9%,transparent)}
.prim{position:relative;aspect-ratio:5/7;border-radius:5.4%/3.9%;overflow:hidden;background:var(--inset)}.prim img{width:100%;height:100%;object-fit:contain;display:block}
.prph{height:100%;display:grid;place-items:center;text-align:center;padding:.6rem;font-size:13px;color:var(--mut)}
.prq{position:absolute;top:6px;right:6px;min-width:26px;height:26px;border-radius:99px;background:var(--c);color:#04201c;font-weight:800;font-size:13px;display:grid;place-items:center;padding:0 .4rem;box-shadow:0 2px 8px rgba(0,0,0,.5)}.prq.hide{display:none}
.prrow{display:flex;align-items:center;gap:.4rem;font-size:13px}.prn{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.prc{display:inline-flex;align-items:center;gap:.15rem;padding:.05rem .2rem;border-radius:99px;background:var(--inset);border:1px solid var(--bd)}
.prc button{width:24px;height:24px;padding:0;border-radius:50%;border:0;background:transparent;color:var(--fg);cursor:pointer;font-size:16px;line-height:1;box-shadow:none}.prc button:hover{background:var(--glass)}.prc b{min-width:1.4em;text-align:center;font-size:13px}
.prset{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:.9rem 1.6rem;margin:1rem 0;padding:1rem;border-radius:14px;background:var(--glass);border:1px solid var(--bd)}
.prset h4{grid-column:1/-1;margin:0;font-size:14px}.prset label.sw{display:flex;align-items:center;gap:.6rem;font-size:14px;cursor:pointer}
.prset label.sw input{appearance:none;width:38px;height:22px;border-radius:99px;background:var(--bd2);position:relative;cursor:pointer;flex:none;transition:background .15s}
.prset label.sw input::after{content:'';position:absolute;left:2px;top:2px;width:18px;height:18px;border-radius:50%;background:#fff;transition:transform .15s}
.prset label.sw input:checked{background:var(--c)}.prset label.sw input:checked::after{transform:translateX(16px)}
.prset .f{display:flex;flex-direction:column;gap:.25rem;font-size:13px;color:var(--mut)}.prset .f select{width:100%}
.prprev{display:flex;gap:1.2rem;align-items:flex-start;flex-wrap:wrap;grid-column:1/-1}
.prpw{background:#fff;box-shadow:0 8px 30px rgba(0,0,0,.5);overflow:hidden;position:relative;flex:none}
.prpw .pgp{transform-origin:0 0}
.pgp{position:relative;background:#fff;overflow:hidden;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.pgp .cd{position:absolute;display:block;z-index:2;object-fit:fill}.pgp .cd.bk{background:#000}
.pgp .bl{position:absolute;background:#000;z-index:1}
.pgp .tk{position:absolute;background:#000;z-index:3}
.prbottom{position:sticky;bottom:0;z-index:30;display:flex;gap:1rem;align-items:center;flex-wrap:wrap;padding:.7rem 1rem;margin-top:1rem;border-radius:14px;background:color-mix(in srgb,var(--bg) 86%,transparent);backdrop-filter:blur(10px);border:1px solid var(--bd)}
.prbottom .sum{font-size:14px;flex:1;min-width:200px}.prbottom .sum small{display:block;color:var(--mut);font-size:12px;margin-top:.1rem}
.prask{--c:#2dd4bf;width:min(460px,92vw);padding:1.4rem 1.5rem;border-radius:18px;background:var(--bg2,var(--bg));border:1px solid var(--bd2);box-shadow:0 20px 60px rgba(0,0,0,.6)}
.prask h3{margin:0 0 .4rem;font-size:19px}.prask p{margin:.3rem 0;color:var(--mut);font-size:13.5px;line-height:1.5}.prask .big{font-size:15px;color:var(--fg)}
.prask .stp{display:flex;align-items:center;gap:.7rem;margin:.9rem 0;font-size:14px}
.prask .stp button{width:30px;height:30px;border-radius:50%;border:1px solid var(--bd2);background:var(--glass);color:var(--fg);font-size:18px;cursor:pointer;box-shadow:none}.prask .stp b{min-width:2ch;text-align:center;font-size:18px}
.prask .row{display:flex;gap:.6rem;flex-wrap:wrap;margin-top:1rem}
#prsheet{display:none}
@media print{
  body>*:not(#prsheet){display:none!important}
  #prsheet{display:block!important}
  html,body{margin:0!important;padding:0!important;background:#fff!important}
  #prsheet .pgp{break-after:page;page-break-after:always}#prsheet .pgp:last-child{break-after:auto;page-break-after:auto}
}
"""

HTML = """<section id=printpanel hidden></section>"""

JS = r"""
/* ---- print cards (visual spoiler + proxy sheets) */
const PR={qty:{},asked:null,D:null,q:'',sel:false,sort:'set',page:0,N:1,
  opts:{crop:false,corners:false,bleed:false,skipb:true,paper:'letter',gap:0,scale:100}};
const PAPERS={letter:['Letter (8.5×11 in)',215.9,279.4],a4:['A4 (210×297 mm)',210,297],legal:['Legal (8.5×14 in)',215.9,355.6],tabloid:['Tabloid (11×17 in)',279.4,431.8],a3:['A3 (297×420 mm)',297,420]};
const PGAPS=[[0,'No gap (adjacent)'],[1,'1 mm'],[2,'2 mm'],[3,'3 mm'],[5,'5 mm']],PSCALES=[105,100,98,95,90,85,80,75,50];
const prCards=()=>(D&&D.cards)||[];
const prIsBasic=c=>/\bbasic\b/i.test(c.type||'')&&/\bland\b/i.test(c.type||'')||/^(plains|island|swamp|mountain|forest)$/i.test(String(c.name||'').trim());
function prQty(i){return PR.qty[i]||0}
function prCopies(){const out=[];let miss=0,cards=0;prCards().forEach((c,i)=>{const n=prQty(i);if(!n)return;if(PR.opts.skipb&&prIsBasic(c))return;cards+=n;const u=drImgFor(c);if(!u){miss+=n;return}for(let k=0;k<n;k++)out.push(u)});return{out,miss,cards}}
function prLayout(){const o=PR.opts,P=PAPERS[o.paper],W=P[1],H=P[2],s=o.scale/100,cw=63*s,ch=88*s,g=+o.gap,m=o.crop?9:5;
  const cols=Math.max(1,Math.floor((W-2*m+g+1e-6)/(cw+g))),rows=Math.max(1,Math.floor((H-2*m+g+1e-6)/(ch+g)));
  return{W,H,cw,ch,g,cols,rows,per:cols*rows}}
function prPage(L,urls){const o=PR.opts,b=o.bleed?3:0,n=urls.length,uc=Math.min(L.cols,n),ur=Math.ceil(n/L.cols);
  const gw=uc*L.cw+(uc-1)*L.g,gh=ur*L.ch+(ur-1)*L.g,x0=(L.W-gw)/2,y0=(L.H-gh)/2,f=v=>Math.round(v*1000)/1000;
  const pos=k=>[x0+(k%L.cols)*(L.cw+L.g),y0+Math.floor(k/L.cols)*(L.ch+L.g)];
  let h=`<div class=pgp style="width:${L.W}mm;height:${L.H}mm">`;
  if(b)urls.forEach((u,k)=>{const[x,y]=pos(k);h+=`<i class=bl style="left:${f(x-b)}mm;top:${f(y-b)}mm;width:${f(L.cw+2*b)}mm;height:${f(L.ch+2*b)}mm"></i>`});
  urls.forEach((u,k)=>{const[x,y]=pos(k);h+=`<img class="cd${o.corners?' bk':''}" alt="" src="${u}" style="left:${f(x)}mm;top:${f(y)}mm;width:${f(L.cw)}mm;height:${f(L.ch)}mm">`});
  if(o.crop){const xs=[],ys=[],gap=b+1.2,len=4;for(let c=0;c<uc;c++){const x=x0+c*(L.cw+L.g);xs.push(x,x+L.cw)}for(let r=0;r<ur;r++){const y=y0+r*(L.ch+L.g);ys.push(y,y+L.ch)}
    [...new Set(xs.map(f))].forEach(x=>{h+=`<u class=tk style="left:${f(x-.12)}mm;top:${f(y0-gap-len)}mm;width:.25mm;height:${len}mm"></u><u class=tk style="left:${f(x-.12)}mm;top:${f(y0+gh+gap)}mm;width:.25mm;height:${len}mm"></u>`});
    [...new Set(ys.map(f))].forEach(y=>{h+=`<u class=tk style="top:${f(y-.12)}mm;left:${f(x0-gap-len)}mm;height:.25mm;width:${len}mm"></u><u class=tk style="top:${f(y-.12)}mm;left:${f(x0+gw+gap)}mm;height:.25mm;width:${len}mm"></u>`})}
  return h+'</div>'}
function prPages(){const{out}=prCopies(),L=prLayout(),pages=[];for(let i=0;i<out.length;i+=L.per)pages.push(out.slice(i,i+L.per));return{pages,L,total:out.length}}
function prSummary(){const c=prCopies(),L=prLayout(),pg=Math.ceil(c.out.length/L.per),P=PAPERS[PR.opts.paper][0].split(' (')[0];
  const sum=$('#prsum');if(sum)sum.innerHTML=`<b>${c.cards}</b> card${c.cards===1?'':'s'} to print${c.out.length?` · <b>${pg}</b> page${pg===1?'':'s'} <span class=mut>(${L.per} per page on ${esc(P)})</span>`:''}${c.miss?`<small>${c.miss} of them have no Magic Set Editor picture yet and will be left out.</small>`:''}`;
  const b=$('#prgo');if(b){b.disabled=!c.out.length;b.textContent=c.out.length?`Print ${c.out.length} card${c.out.length===1?'':'s'}`:'Print'}
  prPreview()}
function prPreview(){const el=$('#prprev');if(!el)return;const{pages,L,total}=prPages();if(!total){el.innerHTML='<div class=mut style="font-size:13px">Add some cards with + below to see how the sheet will look.</div>';return}
  PR.page=Math.min(PR.page,pages.length-1);const k=1.5/3.7795,w=L.W*3.7795*k,h=L.H*3.7795*k;
  el.innerHTML=`<div><div class=prpw style="width:${w}px;height:${h}px"><div style="width:${L.W}mm;height:${L.H}mm;transform:scale(${k});transform-origin:0 0">${prPage(L,pages[PR.page])}</div></div>
   <div class=prbar style="justify-content:center;margin:.4rem 0 0"><button class=prbtn id=prpp ${PR.page?'':'disabled'}>‹</button><span class=mut style="font-size:12.5px">Page ${PR.page+1} of ${pages.length}</span><button class=prbtn id=prpn ${PR.page<pages.length-1?'':'disabled'}>›</button></div></div>
   <div class=mut style="font-size:12.5px;line-height:1.55;max-width:300px" id=prq></div>`;
  $('#prpp').onclick=()=>{PR.page--;prPreview()};$('#prpn').onclick=()=>{PR.page++;prPreview()};prQuality(pages[0][0],L)}
function prQuality(u,L){const q=$('#prq');if(!q||!u)return;const im=new Image();im.onload=()=>{const dpi=Math.round(im.naturalWidth/(L.cw/25.4)),lab=dpi>=280?'sharp':dpi>=200?'good':'a little soft';
  q.innerHTML=`<b style="color:var(--fg)">Picture quality: about ${dpi} dpi</b> (${im.naturalWidth}×${im.naturalHeight} px, ${lab}).<br>Cards print straight from the pictures Magic Set Editor draws, at the size your card style uses, so they match what you see in Magic Set Editor.`};im.src=u}
function prTileHtml(i){const c=prCards()[i],n=prQty(i),u=drImgFor(c);
  return`<div class="prt${n?' on':''}" data-i=${i}><div class=prim>${u?`<img loading=lazy decoding=async alt="" src="${u}">`:`<div class=prph>${esc(c.name)}</div>`}<span class="prq${n?'':' hide'}">${n}</span></div><div class=prrow><span class=prn title="${esc(c.name)}">${esc(c.name)}</span><span class=prc><button data-d=-1 aria-label="One fewer ${esc(c.name)}">−</button><b>${n}</b><button data-d=1 aria-label="One more ${esc(c.name)}">+</button></span></div></div>`}
function prOrder(){const cs=prCards(),idx=cs.map((_,i)=>i),RO={M:0,R:1,U:2,C:3,'':4},CO='WUBRG';
  const col=c=>{if(/\bland\b/i.test(c.type||''))return 8;const s=String(c.cost||'')+String(c.cost2||''),h=CO.split('').filter(x=>s.includes('{'+x)||s.includes(x+'}')||s.includes('/'+x));return h.length>1?6:h.length?CO.indexOf(h[0]):7};
  const mv=c=>{let n=0;String(c.cost||'').replace(/\{([^}]+)\}/g,(m,x)=>{n+=/^\d+$/.test(x)?+x:/^X/i.test(x)?0:1});return n};
  const s=PR.sort;if(s==='name')idx.sort((a,b)=>cs[a].name.localeCompare(cs[b].name));else if(s==='color')idx.sort((a,b)=>col(cs[a])-col(cs[b])||mv(cs[a])-mv(cs[b])||a-b);
  else if(s==='rarity')idx.sort((a,b)=>RO[drRar(cs[a].rarity)]-RO[drRar(cs[b].rarity)]||a-b);else if(s==='mv')idx.sort((a,b)=>mv(cs[a])-mv(cs[b])||a-b);return idx}
function prList(){const el=$('#prlist');if(!el)return;const q=PR.q.trim().toLowerCase(),cs=prCards();
  const ids=prOrder().filter(i=>(!q||cs[i].name.toLowerCase().includes(q))&&(!PR.sel||prQty(i)>0));
  el.innerHTML=ids.length?ids.map(prTileHtml).join(''):`<div class=mut style="grid-column:1/-1;padding:1rem 0">${PR.sel?'No cards selected yet.':'No cards match.'}</div>`}
function prSet(i,n){n=Math.max(0,Math.min(99,n));if(n)PR.qty[i]=n;else delete PR.qty[i];const t=document.querySelector(`#prlist .prt[data-i="${i}"]`);
  if(t){t.classList.toggle('on',n>0);t.querySelector('.prc b').textContent=n;const b=t.querySelector('.prq');b.textContent=n;b.classList.toggle('hide',!n)}}
function prAll(n){PR.qty={};if(n)prCards().forEach((_,i)=>PR.qty[i]=n)}
function prAsk(){const cs=prCards(),n=PR.N,m=document.createElement('div');m.className='dmodal';m.id='prask';
  m.innerHTML=`<div class=prask><h3>What do you want to print?</h3><p class=big><b>${n}× whole set</b> prints ${n} of every card in the set.</p><p>${cs.length} cards in this set${n>1?` → ${cs.length*n} cards`:''}.</p>
  <div class=stp>Copies of every card <button id=prm aria-label="Fewer">−</button><b id=prn2>${n}</b><button id=prp2 aria-label="More">+</button></div>
  <p>After this you can scroll down and add or remove single cards with the + and − next to each name.</p>
  <div class=row><button class="prbtn pri" id=prwhole>Print the whole set ×${n}</button><button class=prbtn id=prpick>Pick cards myself</button></div></div>`;
  document.body.appendChild(m);const close=()=>m.remove();
  m.querySelector('#prm').onclick=()=>{PR.N=Math.max(1,PR.N-1);close();prAsk()};m.querySelector('#prp2').onclick=()=>{PR.N=Math.min(9,PR.N+1);close();prAsk()};
  m.querySelector('#prwhole').onclick=()=>{prAll(PR.N);PR.asked=D;close();prRender()};m.querySelector('#prpick').onclick=()=>{prAll(0);PR.asked=D;close();prRender()};
  m.addEventListener('mousedown',e=>{if(e.target===m){PR.asked=D;close()}})}
function prRender(){const p=$('#printpanel'),o=PR.opts;if(!p||!D)return;
  const sel=(id,arr,v,lab)=>`<select id=${id}>${arr.map(a=>{const val=Array.isArray(a)?a[0]:a;return`<option value="${val}" ${String(val)===String(v)?'selected':''}>${esc(lab?lab(a):Array.isArray(a)?a[1]:a)}</option>`}).join('')}</select>`;
  const sw=(id,t,v)=>`<label class=sw><input type=checkbox id=${id} ${v?'checked':''}>${t}</label>`;
  p.innerHTML=`<div class=dhead><div class=dt>Print cards</div><span class=mut style="font-size:13px">Print the whole set or just the cards you pick, on proxy sheets.</span></div>
  <div class=drender id=prender></div>
  <div class=prbar><input type=search id=prq2 placeholder="Search cards" value="${esc(PR.q)}"><select id=prsort>${[['set','Set order'],['name','Name'],['color','Colour'],['rarity','Rarity'],['mv','Mana value']].map(a=>`<option value=${a[0]} ${PR.sort===a[0]?'selected':''}>Sort: ${a[1]}</option>`).join('')}</select>
   <label><input type=checkbox id=prsel ${PR.sel?'checked':''}> Only selected</label>
   <button class=prbtn id=prwhole2>Whole set ×…</button><button class=prbtn id=prclear>Clear all</button></div>
  <div class=prgrid id=prlist></div>
  <div class=prset><h4>Print settings</h4>
   ${sw('prcrop','Crop marks',o.crop)}${sw('prcorn','Black corners',o.corners)}${sw('prbleed','Bleed',o.bleed)}${sw('prskip','Skip basic lands',o.skipb)}
   <div class=f>Paper${sel('prpaper',Object.keys(PAPERS),o.paper,k=>PAPERS[k][0])}</div>
   <div class=f>Gap${sel('prgap',PGAPS,o.gap)}</div>
   <div class=f>Scale${sel('prscale',PSCALES,o.scale,v=>v+'%')}</div>
   <div class=prprev id=prprev></div></div>
  <div class=prbottom><div class=sum id=prsum></div><button class="prbtn pri" id=prgo>Print</button></div>`;
  const on=(id,ev,f)=>{const e=$(id);if(e)e[ev]=f},chg=(id,k,f)=>on(id,'onchange',e=>{o[k]=f($(id));prSummary()});
  chg('#prcrop','crop',e=>e.checked);chg('#prcorn','corners',e=>e.checked);chg('#prbleed','bleed',e=>e.checked);chg('#prskip','skipb',e=>e.checked);
  chg('#prpaper','paper',e=>e.value);chg('#prgap','gap',e=>+e.value);chg('#prscale','scale',e=>+e.value);
  $('#prq2').oninput=e=>{PR.q=e.target.value;prList()};$('#prsort').onchange=e=>{PR.sort=e.target.value;prList()};$('#prsel').onchange=e=>{PR.sel=e.target.checked;prList()};
  $('#prwhole2').onclick=prAsk;$('#prclear').onclick=()=>{prAll(0);prList();prSummary()};$('#prgo').onclick=prPrint;
  $('#prlist').onclick=e=>{const b=e.target.closest('button[data-d]');if(!b)return;const t=b.closest('.prt'),i=+t.dataset.i;prSet(i,prQty(i)+(+b.dataset.d));if(PR.sel&&!prQty(i))prList();prSummary()};
  prList();prSummary();drRenderBox()}
async function prPrint(){const{pages,L,total}=prPages();if(!total)return;prSheetOff();
  const old=document.getElementById('prstyle');if(old)old.remove();const st=document.createElement('style');st.id='prstyle';st.textContent=`@page{size:${L.W}mm ${L.H}mm;margin:0}`;document.head.appendChild(st);
  const sh=document.createElement('div');sh.id='prsheet';sh.innerHTML=pages.map(p=>prPage(L,p)).join('');document.body.appendChild(sh);
  drToast('Preparing '+total+' card'+(total===1?'':'s')+' for printing…');
  const imgs=[...sh.querySelectorAll('img')];await Promise.race([Promise.all(imgs.map(i=>i.complete?Promise.resolve():new Promise(r=>{i.onload=i.onerror=r}))),new Promise(r=>setTimeout(r,20000))]);
  addEventListener('afterprint',prSheetOff,{once:true});setTimeout(()=>window.print(),60)}
function prSheetOff(){const s=document.getElementById('prsheet');if(s)s.remove();const t=document.getElementById('prstyle');if(t)t.remove()}
let prSeen=-1;function prOnImgs(){const p=document.getElementById('printpanel');if(!p||p.hidden||DR.imgs.size===prSeen)return;prSeen=DR.imgs.size;prList();prSummary()}
function prReset(){prSheetOff();const p=$('#printpanel');if(p)p.hidden=true;const m=document.getElementById('prask');if(m)m.remove();const b=$('#printbtn');if(b){b.classList.remove('on');b.textContent='Print'}DR.rbAll=false;DR.rbTarget='#drender'}
function prOpen(){if(!D||D.mode==='text')return;drReset();DR.on=false;$('#hero').hidden=true;$('#dash').hidden=true;$('#printpanel').hidden=false;const b=$('#printbtn');b.classList.add('on');b.textContent='Back to cards';
  $('#filters').classList.add('chartmode');['#q','#sortwrap','#collapse'].forEach(x=>$(x).hidden=true);window.scrollTo(0,0);
  DR.rbAll=true;DR.rbTarget='#prender';if(PR.D!==D){PR.D=D;PR.qty={};PR.q='';PR.sel=false;PR.page=0;PR.asked=null}
  prRender();if(PR.asked!==D)prAsk();drRenderStart(false)}
$('#printbtn').onclick=()=>$('#printpanel').hidden?prOpen():showDash();
"""
