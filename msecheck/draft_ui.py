"""Draft simulator (Extras > Draft): open booster packs with a card-back flip reveal, or draft them against bots.
Everything runs in the page; the cards come from the set that is open. The pieces below are spliced into web_ui.PAGE."""

CSS = r"""
.glassbtn{--c:#a78bfa;display:inline-flex;align-items:center;padding:.3rem .8rem;border-radius:99px;font-size:12.5px;font-weight:650;color:var(--c);border:1px solid color-mix(in srgb,var(--c) 58%,transparent);background:color-mix(in srgb,var(--c) 13%,transparent);box-shadow:none;backdrop-filter:none}
:root[data-theme=light] .glassbtn{--c:#6d46c9}
.glassbtn::before{content:'';width:8px;height:8px;border-radius:50%;background:currentColor;opacity:.9;margin-right:.45rem}
.glassbtn:hover{border-color:var(--c);background:color-mix(in srgb,var(--c) 20%,transparent);filter:none}.glassbtn:focus,.glassbtn:focus-visible{outline:none}.glassbtn.on{color:var(--fg);border-color:var(--c);background:color-mix(in srgb,var(--c) 26%,transparent)}
#draftpanel{--c:#a78bfa}:root[data-theme=light] #draftpanel{--c:#7c5ad8}
.dset{padding:1.3rem 1.4rem;margin:.9rem 0}.dset h2{margin:0 0 .2rem;font-size:1.4rem}
.drow{display:flex;gap:.8rem;flex-wrap:wrap;align-items:center;margin:.8rem 0}.drow label{display:inline-flex;gap:.45rem;align-items:center;font-size:13.5px}
.drow select,.drow input[type=number]{padding:.3rem .5rem;border-radius:8px;border:1px solid var(--bd2);background:var(--inset);color:var(--fg);font:inherit}
.dseg{display:inline-flex;border:1px solid var(--bd2);border-radius:99px;overflow:hidden}.dseg button{padding:.4rem 1rem;font-size:13px;border:0;background:transparent;color:var(--fg);cursor:pointer;box-shadow:none;border-radius:0}.dseg button.on{background:color-mix(in srgb,var(--c) 28%,transparent);font-weight:650}
.dgo{padding:.65rem 1.6rem;font-size:15px;font-weight:650;border-radius:99px;border:1px solid var(--c);background:color-mix(in srgb,var(--c) 30%,transparent);color:var(--fg);cursor:pointer}.dgo:hover{background:color-mix(in srgb,var(--c) 45%,transparent)}
.darch{display:flex;gap:.4rem;flex-wrap:wrap;margin:.5rem 0}.darch span{padding:.2rem .65rem;border-radius:99px;border:1px solid var(--bd2);font-size:12.5px;background:var(--glass)}
.dhead{display:flex;align-items:center;gap:1.8rem;flex-wrap:wrap;padding:.7rem 1rem;margin:.6rem 0;border-radius:14px;background:var(--glass);border:1px solid var(--bd);font-size:15px}
.dhead .dt{font-weight:750;font-size:19px;letter-spacing:.02em}.dhead .dz{margin-left:auto;display:flex;gap:.5rem;align-items:center}.dhead .dz button{border:0;background:transparent;color:var(--fg);font-size:17px;cursor:pointer;padding:0 .2rem;box-shadow:none}
.dhead input[type=range]{width:150px;accent-color:var(--c)}
.dgrid{display:flex;flex-wrap:wrap;gap:16px;justify-content:center;perspective:1400px;padding:1rem 0 1.5rem;min-height:300px}
.mcw{width:var(--cw,210px);aspect-ratio:5/7;position:relative;transform-style:preserve-3d;cursor:pointer;transition:transform .15s}
.mcw:hover{transform:translateY(-6px)}.mcw.sel{transform:translateY(-10px)}
.mcw.sel::before{content:'';position:absolute;inset:-5px;border-radius:5.4%/3.9%;box-shadow:0 0 0 3px var(--c),0 0 22px 4px color-mix(in srgb,var(--c) 70%,transparent);pointer-events:none}
.flipper{position:absolute;inset:0;transform-style:preserve-3d;transition:transform .62s cubic-bezier(.25,.85,.3,1.12)}.flipper.up{transform:rotateY(180deg)}
.fc{position:absolute;inset:0;border-radius:5.4%/3.9%;backface-visibility:hidden;-webkit-backface-visibility:hidden;overflow:hidden;container-type:inline-size;box-shadow:0 6px 20px rgba(0,0,0,.45)}
.fc.fr{transform:rotateY(180deg);background:#0b0b0b;color:#161310}.fc.bk{background:var(--back) center/100% 100% no-repeat,#1d1740}
.dealin{animation:dealin .45s cubic-bezier(.2,.9,.3,1) backwards}@keyframes dealin{from{opacity:0;transform:translateY(-40px) scale(.88)}to{opacity:1;transform:none}}
.mcw.glowR::after,.mcw.glowM::after{content:'';position:absolute;inset:-4px;border-radius:5.4%/3.9%;pointer-events:none;opacity:0;animation:glow 1.5s ease .25s}
.mcw.glowR::after{box-shadow:0 0 38px 10px #e8c24a}.mcw.glowM::after{box-shadow:0 0 44px 14px #ee7a30}@keyframes glow{0%{opacity:0}30%{opacity:1}100%{opacity:0}}
.mf{position:absolute;inset:3.4cqw;border-radius:3.6cqw;font-family:"Palatino Linotype","Book Antiqua",Palatino,Georgia,serif;background:var(--f1);overflow:hidden;border:.7cqw solid #0d0d0d}
.mn,.mt{position:absolute;left:3.2cqw;right:3.2cqw;display:flex;align-items:center;gap:1.5cqw;padding:0 2.2cqw;border-radius:2.4cqw;background:linear-gradient(180deg,var(--f2),color-mix(in srgb,var(--f2) 82%,#000));border:.5cqw solid rgba(0,0,0,.55);box-shadow:0 .6cqw 0 rgba(255,255,255,.25) inset}
.mn{top:2.9cqw;height:8.4cqw;font-weight:800;font-size:6cqw;justify-content:space-between}.mn b{overflow:hidden;white-space:nowrap;text-overflow:ellipsis;font-weight:800}
.mn .mcost{display:inline-flex;gap:.3cqw;flex:none}.mn .mcost img{height:5.6cqw!important;width:5.6cqw!important}
.ma{position:absolute;left:4.2cqw;right:4.2cqw;top:12cqw;height:61.8cqw;border:.7cqw solid rgba(0,0,0,.75);background:linear-gradient(145deg,var(--f1),color-mix(in srgb,var(--f1) 45%,#000));overflow:hidden}
.ma img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}.ma .wm{position:absolute;inset:0;display:grid;place-items:center;font-size:30cqw;opacity:.16;font-weight:800;color:#fff}
.mt{top:74.2cqw;height:7.6cqw;font-size:5.2cqw;font-weight:700;justify-content:space-between}.mt span{overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
.rr{flex:none;width:3.6cqw;height:3.6cqw;border-radius:50%;background:#111;border:.5cqw solid #000}.rr.U{background:#c9d2d8}.rr.R{background:#e0b83a}.rr.M{background:#ee6b2a}
.mx{position:absolute;left:4.4cqw;right:4.4cqw;top:83cqw;bottom:6.7cqw;background:var(--f3);border:.6cqw solid rgba(0,0,0,.6);padding:2cqw 2.4cqw;overflow:hidden;font-size:5.2cqw;line-height:1.18}
.mx p{margin:0 0 1.3cqw}.mx i{font-style:italic}.mx .fl{border-top:.4cqw solid rgba(0,0,0,.25);margin-top:1.6cqw;padding-top:1.4cqw;font-style:italic;opacity:.85}
.mx img.sym{height:1.05em!important}
.mpt{position:absolute;right:4.2cqw;bottom:4.2cqw;min-width:16cqw;height:8cqw;display:grid;place-items:center;font-weight:800;font-size:5.4cqw;border-radius:2cqw;background:linear-gradient(180deg,var(--f2),color-mix(in srgb,var(--f2) 80%,#000));border:.6cqw solid rgba(0,0,0,.7)}
.mfoot{position:absolute;left:5cqw;right:5cqw;bottom:1.2cqw;font-size:3cqw;color:#fff;opacity:.85;display:flex;justify-content:space-between;text-shadow:0 0 2px #000}
.cW{--f1:#e8e1c9;--f2:#f6f2e3;--f3:#fbf8ee}.cU{--f1:#2f78b8;--f2:#b8d3ea;--f3:#dae8f4}.cB{--f1:#38353a;--f2:#b5aca8;--f3:#d5cfcb}.cR{--f1:#cc5a45;--f2:#f0bfb0;--f3:#f5dcd2}.cG{--f1:#2f8a57;--f2:#b9d5b0;--f3:#dbe9d5}.cGold{--f1:#c9a540;--f2:#ead98f;--f3:#f2e8bf}.cA{--f1:#8b949c;--f2:#d3d9de;--f3:#e4e8eb}.cL{--f1:#a48d69;--f2:#ddd1b8;--f3:#ebe3d0}.cC{--f1:#a2a2a2;--f2:#dcdcdc;--f3:#ececec}
.dpool{margin:.6rem 0 2rem;border-radius:14px;background:var(--glass);border:1px solid var(--bd);padding:.6rem .9rem}.dpool>button{border:0;background:transparent;color:var(--fg);font-weight:650;cursor:pointer;font-size:14px;box-shadow:none;padding:0}
.dpcols{display:flex;gap:.8rem;flex-wrap:wrap;margin-top:.6rem}.dpcol{min-width:140px;flex:1}.dpcol h5{margin:0 0 .3rem;font-size:12px;color:var(--mut);text-transform:uppercase;letter-spacing:.06em}
.pk{display:flex;gap:.4rem;align-items:center;padding:.18rem .45rem;margin:.12rem 0;border-radius:7px;font-size:12.5px;cursor:pointer;background:var(--inset);border-left:4px solid var(--b,#999)}.pk:hover{background:var(--glass)}.pk .mcost{margin-left:auto}.pk .mcost img{height:.95em!important}
.pk.cW{--b:#d9d0b4}.pk.cU{--b:#4e86c4}.pk.cB{--b:#6b6568}.pk.cR{--b:#c6563f}.pk.cG{--b:#528d56}.pk.cGold{--b:#c9a540}.pk.cA{--b:#8b949c}.pk.cL{--b:#a48d69}.pk.cC{--b:#a2a2a2}
.dbar{display:flex;height:10px;border-radius:99px;overflow:hidden;background:var(--inset);margin:.4rem 0}.dbar i{display:block}
.dtabs{display:flex;gap:.4rem;margin:.8rem 0}.dtabs button{padding:.4rem 1rem;border-radius:99px;border:1px solid var(--bd2);background:var(--glass);color:var(--fg);cursor:pointer;font-size:13px;box-shadow:none}.dtabs button.on{border-color:var(--c);background:color-mix(in srgb,var(--c) 26%,transparent);font-weight:650}
.dcurve{display:flex;gap:.35rem;align-items:flex-end;height:80px;margin:.5rem 0}.dcurve div{flex:1;text-align:center;font-size:11px;color:var(--mut)}.dcurve i{display:block;background:var(--c);border-radius:4px 4px 0 0;margin-bottom:2px;min-height:2px}
.dbots{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:.8rem}.dbot{padding:.8rem 1rem}.dbot h4{margin:0 0 .2rem}
.dmodal{position:fixed;inset:0;z-index:120;display:grid;place-items:center;background:rgba(0,0,0,.72);backdrop-filter:blur(6px)}.dmodal .mcw{--cw:min(360px,80vw);cursor:default}.dmodal .mcw:hover{transform:none}
.dtoast{position:fixed;bottom:22px;left:50%;transform:translateX(-50%);z-index:130;padding:.5rem 1.1rem;border-radius:99px;background:var(--glass);border:1px solid var(--bd2);backdrop-filter:blur(10px);font-size:13px}
.fc.ci{background:#000}.fc.ci img{width:100%;height:100%;display:block;object-fit:fill}
.drender{margin:.8rem 0;padding:.8rem 1rem;border-radius:12px;background:var(--inset);border:1px solid var(--bd)}.drender h4{margin:0 0 .25rem;font-size:14px}
.drender input[type=text]{width:min(520px,100%);padding:.35rem .6rem;border-radius:8px;border:1px solid var(--bd2);background:var(--glass);color:var(--fg);font:inherit;font-size:13px}
.dprog{height:8px;border-radius:99px;background:var(--glass);overflow:hidden;margin:.45rem 0}.dprog i{display:block;height:100%;background:var(--c);transition:width .4s}
.dsmall{padding:.3rem .9rem;font-size:13px}
.dpickbar{position:sticky;bottom:12px;z-index:20;display:flex;justify-content:center;pointer-events:none}.dpickbar button{pointer-events:auto}
"""

HTML = r"""<section id=draftpanel hidden></section>"""

JS = r"""
/* ---------------------------------------------------------------- draft simulator */
const DR={on:false,cfg:{mode:'draft',players:8,packs:3,size:15,flip:true,timer:0,cw:210,auto:true},view:'setup',tabs:'deck',imgs:new Map(),render:{state:'idle',files:[]},rkey:''};
const COLS='WUBRG',DPAIRS=['WU','WB','WR','WG','UB','UR','UG','BR','BG','RG'];
const GUILD={WU:'Azorius',WB:'Orzhov',WR:'Boros',WG:'Selesnya',UB:'Dimir',UR:'Izzet',UG:'Simic',BR:'Rakdos',BG:'Golgari',RG:'Gruul'};
const DCNAME={W:'White',U:'Blue',B:'Black',R:'Red',G:'Green'},CHEX={W:'#e6dcb8',U:'#4e86c4',B:'#6e6670',R:'#c6563f',G:'#528d56'};
const RANKN={C:'Common',U:'Uncommon',R:'Rare',M:'Mythic rare'};
const shuf=a=>{for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
const MANA=__MANA__;
function drBack(){const s=`<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 500 700'><defs><pattern id='p' width='28' height='28' patternUnits='userSpaceOnUse' patternTransform='rotate(45)'><rect width='28' height='28' fill='#1e1842'/><path d='M0 14h28M14 0v28' stroke='#2a2358' stroke-width='2'/></pattern><radialGradient id='g' cx='50%' cy='45%' r='60%'><stop offset='0' stop-color='#4a3a8c'/><stop offset='1' stop-color='#1a1438'/></radialGradient></defs><rect width='500' height='700' rx='34' fill='#0d0a1e'/><rect x='22' y='22' width='456' height='656' rx='20' fill='url(#p)' stroke='#c9a540' stroke-width='5'/><rect x='40' y='40' width='420' height='620' rx='12' fill='none' stroke='#c9a540' stroke-width='2' opacity='.7'/><ellipse cx='250' cy='350' rx='165' ry='250' fill='url(#g)' stroke='#c9a540' stroke-width='5'/><ellipse cx='250' cy='350' rx='140' ry='224' fill='none' stroke='#c9a540' stroke-width='1.5' opacity='.6'/><path d='M250 150 L312 262 L250 374 L188 262Z' fill='#0d0a1e' stroke='#c9a540' stroke-width='4'/><circle cx='250' cy='262' r='26' fill='#c9a540'/><circle cx='250' cy='262' r='15' fill='#1a1438'/><path d='M168 418h164' stroke='#c9a540' stroke-width='2' opacity='.6'/>${[...'WUBRG'].map((k,i)=>`<image x='${250+(i-2)*60-25}' y='${436}' width='50' height='50' href='data:image/png;base64,${MANA[k]}'/>`).join('')}<text x='250' y='92' font-family='Georgia,serif' font-size='34' fill='#c9a540' text-anchor='middle' letter-spacing='6'>DRAFT</text><text x='250' y='632' font-family='Georgia,serif' font-size='34' fill='#c9a540' text-anchor='middle' letter-spacing='6' transform='rotate(180 250 622)'>DRAFT</text></svg>`;
  document.documentElement.style.setProperty('--back',`url("data:image/svg+xml;utf8,${encodeURIComponent(s)}")`)}
drBack();
function drKey(s){return String(s||'').toLowerCase().replace(/\.[a-z0-9]{2,4}$/,'').replace(/[^\p{L}\p{N}]+/gu,'')}
function drImgFor(c){const k=drKey(String(c.name||'').split('//')[0]);if(!k)return null;if(DR.imgs.has(k))return DR.imgs.get(k);
  if(k.length>3)for(const [fk,u] of DR.imgs){if(fk.length>k.length&&fk.length<=k.length+4&&fk.startsWith(k)&&/^\d*$/.test(fk.slice(k.length)))return u}return null}
function drMatched(){return DR.cards?DR.cards.filter(c=>drImgFor(c)).length:0}
function drRar(r){r=String(r||'').toLowerCase();return /mythic/.test(r)?'M':/rare/.test(r)?'R':/uncommon/.test(r)?'U':/common/.test(r)?'C':''}
function drCost(cost){cost=String(cost||'').split('//')[0];const toks=cost.indexOf('{')>=0?(cost.match(/\{[^{}]+\}/g)||[]).map(t=>t.slice(1,-1)):(cost.match(/\d+|[A-Za-z](?:\/[A-Za-z0-9])*/g)||[]);let mv=0;const cs=new Set(),pips={};
  for(const t of toks){const u=t.toUpperCase();if(/^\d+$/.test(u)){mv+=+u;continue}if(/^[XYZ]$/.test(u))continue;mv++;(u.match(/[WUBRG]/g)||[]).forEach(x=>{cs.add(x);pips[x]=(pips[x]||0)+1})}return{mv,colors:COLS.split('').filter(x=>cs.has(x)),pips}}
function drRate(c){let s={C:1,U:1.9,R:2.8,M:3.4}[c.rar]||1;const t=c.text,mv=c.mv;
  if(c.land){return c.fix.length>=2?1+.4*c.fix.length:.3}
  if(c.creature){const pt=String(c.pt||'').split('/'),p=parseFloat(pt[0])||0,th=parseFloat(pt[1])||0,exp=Math.max(1,mv*1.6+1);s+=((p*1.15+th*.85)/exp-1)*1.6}
  const kw=[[/\bflying\b/,.9],[/\bdeathtouch\b/,.7],[/\blifelink\b/,.5],[/\btrample\b/,.3],[/\bhaste\b/,.3],[/\bfirst strike\b/,.5],[/\bdouble strike\b/,1.4],[/\bmenace\b/,.5],[/\bhexproof\b/,.4],[/\bindestructible\b/,.8],[/\bvigilance\b/,.2],[/\breach\b/,.2]];
  kw.forEach(([r,v])=>{if(r.test(t))s+=v});
  if(/destroy target|exile target|deals? (?:\d+|x) damage to (?:any|target|each)|gets? -\d+\/-\d+|\bfights?\b|target (?:player|opponent) sacrifices/.test(t))s+=1.8;
  else if(/return target [^.]*to its owner's hand/.test(t))s+=.6;
  if(/destroy all|each creature (?:gets|deals)|deals? \d+ damage to each creature/.test(t))s+=1;
  if(/draw (?:a|two|three|x|that many) cards?/.test(t))s+=.7;
  if(/create (?:a|an|one|two|three|x|\w+) [^.]*tokens?/.test(t))s+=.6;
  if(/\+1\/\+1 counter/.test(t))s+=.35;
  if(/search your library for (?:a|up to \w+) (?:basic )?lands?/.test(t))s+=.4;
  if(/counter target (?:spell|noncreature)/.test(t))s+=.7;
  if(/when(?:ever)? [^,.]*(?:enters|attacks|dies)|at the beginning of/.test(t))s+=.35;
  if(mv>=6&&c.rar!=='R'&&c.rar!=='M')s-=(mv-5)*.35;if(mv===0)s-=.3;
  return Math.max(.1,s)}
function drPool(){const raw=(D&&D.cards)||[];const any=raw.some(c=>drRar(c.rarity));const out=[];
  raw.forEach(c=>{const ty=String(c.type||'');if(/\b(token|emblem|basic|reminder|msemar)\b/i.test(ty)||!String(c.name||'').trim()||/^\(unnamed/.test(c.name))return;
    let r=drRar(c.rarity);if(!r){if(any)return;r='C'}
    const pc=drCost(c.cost),text=String(c.rules||'').toLowerCase().replace(/\([^)]*\)/g,'');
    const land=/\bland\b/i.test(ty);let fix=[];if(land){const m=text.match(/add [^.\n]*/g)||[];COLS.split('').forEach(x=>{if(m.some(l=>l.indexOf('{'+x.toLowerCase()+'}')>=0||/\bany color\b/.test(l)||l.indexOf('{'+x+'}')>=0))fix.push(x)})
      if(/any color|one mana of any/.test(text))fix=COLS.split('')}
    const o={id:c.idx,name:c.name,cost:c.cost,type:ty,rules:c.rules||'',flavor:c.flavor||'',pt:c.pt||'',loyalty:c.loyalty||'',rar:r,image:c.image||'',artist:c.artist||'',mv:pc.mv,colors:pc.colors,pips:pc.pips,text,
      creature:/\bcreature\b/i.test(ty),land,artifact:/\bartifact\b/i.test(ty),fix};o.rate=drRate(o);out.push(o)});return out}
function drFrame(c){if(c.colors.length>=2)return'cGold';if(c.colors.length===1)return'c'+c.colors[0];if(c.land)return'cL';if(c.artifact)return'cA';return'cC'}
function drRules(t){return String(t||'').split('\n').map(l=>l.trim()).filter(Boolean).map(l=>`<p>${S(esc(l).replace(/\(([^()]*)\)/g,'<i>($1)</i>'))}</p>`).join('')}
function drFace(c,up,extra){const nm=esc(c.name),fr=drFrame(c),fl=String(c.flavor||'').trim(),im=drImgFor(c);
  if(im)return `<div class="mcw ${extra||''}" data-uid="${c.uid||''}" data-id="${c.id}"><div class="flipper${up?' up':''}"><div class="fc bk"></div><div class="fc fr ci"><img src="${im}" alt="${nm}" draggable=false></div></div></div>`;
  return `<div class="mcw ${extra||''}" data-uid="${c.uid||''}" data-id="${c.id}"><div class="flipper${up?' up':''}"><div class="fc bk"></div><div class="fc fr"><div class="mf ${fr}"><div class="mn"><b>${nm}</b><span class=mcost>${symCost(c.cost)}</span></div>
  <div class=ma><div class=wm>${esc((c.type.match(/[A-Za-z]/)||[''])[0])}</div>${c.image?`<img loading=lazy src="/art?n=${encodeURIComponent(c.image)}" alt="" onerror="this.remove()">`:''}</div>
  <div class=mt><span>${esc(c.type)}</span><i class="rr ${c.rar}" title="${RANKN[c.rar]}"></i></div>
  <div class=mx><div class=fit>${drRules(c.rules)}${fl?`<div class=fl>${esc(fl)}</div>`:''}</div></div>
  ${c.pt?`<div class=mpt>${esc(c.pt)}</div>`:c.loyalty?`<div class=mpt>${esc(c.loyalty)}</div>`:''}
  <div class=mfoot><span>${esc(c.artist||'')}</span><span>${c.rar} · ${esc(S0())}</span></div></div></div></div></div>`}
function S0(){return (D&&D.file||'').replace(/\.[^.]*$/,'').slice(0,18)}
function drFit(root){(root||document).querySelectorAll('#draftpanel .mx,.dmodal .mx').forEach(b=>{const f=b.querySelector('.fit');if(!f)return;const w=b.closest('.fc').clientWidth||200;let fs=w*.052;b.style.fontSize=fs+'px';let n=0;while(f.scrollHeight>b.clientHeight-2&&fs>w*.028&&n++<40){fs-=w*.0012;b.style.fontSize=fs+'px'}})}
/* ---- packs and bots */
function drPrepPools(){const all=DR.cards,by=r=>all.filter(c=>c.rar===r);DR.pools={C:by('C'),U:by('U'),R:by('R'),M:by('M')}}
function drMakePack(){const P=DR.pools,size=DR.cfg.size,used=new Set(),pack=[];const take=(arr,n)=>{const a=shuf(arr.filter(c=>!used.has(c.id)));const r=a.slice(0,n);r.forEach(c=>used.add(c.id));return r};
  const nU=size>=8?3:1,nR=size>=5?1:0,nC=Math.max(0,size-nU-nR);
  let rareArr=P.R.length?P.R:P.M;if(P.M.length&&P.R.length&&Math.random()<1/8)rareArr=P.M;
  pack.push(...take(rareArr,nR));pack.push(...take(P.U,nU));
  const bucket=k=>P.C.filter(c=>(k==='X'?(c.colors.length!==1):(c.colors.length===1&&c.colors[0]===k)));let cs=[],order=shuf(COLS.split(''));let guard=0;
  while(cs.length<nC&&guard++<60){const k=order[cs.length%5];const got=take(bucket(k),1);if(got.length)cs.push(...got);else{const any=take(P.C,1);if(any.length)cs.push(...any);else break}}
  pack.push(...cs);
  if(pack.length<size){const rest=take(DR.cards,size-pack.length);pack.push(...rest)}
  const rk={M:0,R:0,U:1,C:2};pack.sort((a,b)=>rk[a.rar]-rk[b.rar]);return pack.map(c=>({...c,uid:++DR.uid}))}
function drArchStrength(){const m={};DPAIRS.forEach(p=>m[p]=0);DR.cards.forEach(c=>{if(c.colors.length===2){const k=COLS.split('').filter(x=>c.colors.includes(x)).join('');m[k]=(m[k]||0)+2}else if(c.colors.length===1){DPAIRS.forEach(p=>{if(p.includes(c.colors[0]))m[p]+=.25})}});return m}
function drNewBots(){const n=DR.cfg.players-1,st=drArchStrength();const ranked=DPAIRS.map(p=>[p,st[p]*(0.8+Math.random()*.4)+Math.random()*.5]).sort((a,b)=>b[1]-a[1]).map(x=>x[0]);
  DR.bots=Array.from({length:n},(_,i)=>{const pr=ranked[i%ranked.length];const cw={};pr.split('').forEach(x=>cw[x]=3);return{name:'Bot '+(i+1),picks:[],cw,lean:pr}})}
function drBotPair(b){const e=Object.entries(b.cw).sort((a,c)=>c[1]-a[1]);return e.slice(0,2).map(x=>x[0])}
function drBotChoose(b,hand){const pair=drBotPair(b),early=b.picks.length<5;let best=-1,bi=0;
  hand.forEach((c,i)=>{let f=1;const cols=c.land?c.fix:c.colors;
    if(early){const tot=Object.values(b.cw).reduce((a,x)=>a+x,0)||1;f=1+.18*cols.reduce((a,x)=>a+(b.cw[x]||0),0)/tot}
    else if(c.land){f=c.fix.length>=2&&c.fix.every(x=>pair.includes(x))?.9:.3}
    else if(!c.colors.length)f=.95;
    else{const inn=c.colors.filter(x=>pair.includes(x)).length;f=inn===c.colors.length?(c.colors.length>1?1.3:1):inn>0?.4:.2}
    const sc=c.rate*f*(.92+Math.random()*.16);if(sc>best){best=sc;bi=i}});return bi}
function drBotTake(b,c){b.picks.push(c);const cols=c.colors.length?c.colors:[];cols.forEach(x=>b.cw[x]=(b.cw[x]||0)+c.rate/cols.length)}
/* ---- deck building */
function drCurve(cand,n){const caps={0:4,1:4,2:7,3:6,4:5,5:4,6:3},cap=m=>caps[Math.min(6,m)],cnt={},out=[];const add=c=>{out.push(c);const k=Math.min(6,c.mv);cnt[k]=(cnt[k]||0)+1};
  const s=cand.slice().sort((a,b)=>b.rate-a.rate);const left=new Set(s);
  s.filter(c=>c.creature).slice(0,13).forEach(c=>{if((cnt[Math.min(6,c.mv)]||0)<cap(c.mv)){add(c);left.delete(c)}});
  s.forEach(c=>{if(out.length>=n||!left.has(c))return;if((cnt[Math.min(6,c.mv)]||0)<cap(c.mv)){add(c);left.delete(c)}});
  s.forEach(c=>{if(out.length<n&&left.has(c)){add(c);left.delete(c)}});return out.slice(0,n)}
function drBuild(picks){const spells=picks.filter(c=>!c.land);let best=null;
  DPAIRS.concat(COLS.split('')).forEach(pr=>{const cols=pr.split('');const cand=spells.filter(c=>c.colors.every(x=>cols.includes(x)));const sel=drCurve(cand,23);
    let sc=sel.reduce((a,c)=>a+c.rate,0)-(23-sel.length)*2.5-(cols.length===1?1.2:0);const cr=sel.filter(c=>c.creature).length;if(cr<12)sc-=(12-cr)*.5;
    if(!best||sc>best.sc)best={sc,cols,sel,cand}});
  const cols=best.cols;let sel=best.sel;
  if(sel.length<23){const rest=spells.filter(c=>!sel.includes(c)).sort((a,b)=>b.rate-a.rate);sel=sel.concat(rest.slice(0,23-sel.length))}
  const nonb=picks.filter(c=>c.land&&c.fix.length&&c.fix.some(x=>cols.includes(x))).sort((a,b)=>b.rate-a.rate).slice(0,3);
  const avg=sel.reduce((a,c)=>a+c.mv,0)/Math.max(1,sel.length),total=avg<2.6?16:17,bn=Math.max(0,total-nonb.length);
  const pip={};cols.forEach(x=>pip[x]=1);sel.forEach(c=>cols.forEach(x=>pip[x]+=(c.pips[x]||0)));const ps=cols.reduce((a,x)=>a+pip[x],0);const bas={};let used=0;
  cols.forEach((x,i)=>{const v=i===cols.length-1?bn-used:Math.round(bn*pip[x]/ps);bas[x]=Math.max(cols.length>1?5:0,v);used+=bas[x]});
  const over=Object.values(bas).reduce((a,x)=>a+x,0)-bn;if(over>0){const big=cols.slice().sort((a,b)=>bas[b]-bas[a])[0];bas[big]-=over}
  return{cols,spells:sel,nonb,basics:bas,side:picks.length-sel.length-nonb.length}}
const BASIC={W:'Plains',U:'Island',B:'Swamp',R:'Mountain',G:'Forest'};
function drList(d){const m={};d.spells.concat(d.nonb).forEach(c=>m[c.name]=(m[c.name]||0)+1);return Object.entries(m).map(([n,k])=>k+' '+n).concat(Object.entries(d.basics).filter(x=>x[1]>0).map(([x,k])=>k+' '+BASIC[x])).join('\n')}
function drGuild(cols){return cols.length===2?(GUILD[COLS.split('').filter(x=>cols.includes(x)).join('')]||''):''}
/* ---- screens */
function drToast(t){const d=document.createElement('div');d.className='dtoast';d.textContent=t;document.body.appendChild(d);setTimeout(()=>d.remove(),1700)}
function drShow(c){const m=document.createElement('div');m.className='dmodal';m.innerHTML=drFace({...c,uid:''},true);m.onclick=()=>m.remove();document.body.appendChild(m);drFit(m)}
function drMini(c){return `<div class="pk ${drFrame(c)}" data-id="${c.id}" title="${esc(c.name)}"><span>${esc(c.name)}</span><span class=mcost>${symCost(c.cost)}</span></div>`}
function drClear(){clearInterval(DR.tm);DR.tm=null}
function drSetup(){drClear();DR.view='setup';const P=drPool(),n=r=>P.filter(c=>c.rar===r).length,st=DR.cfg;
  const arch=drArchStrengthFor(P);
  $('#draftpanel').innerHTML=`<div class="glass dset"><h2>Draft simulator</h2><span class=mut>Open booster packs from the set that is open, or draft them against bots that build decks around the set's colour pairs.</span>
  <div class=drow><div class=dseg id=dmode><button data-m=draft class="${st.mode==='draft'?'on':''}">Draft with bots</button><button data-m=open class="${st.mode==='open'?'on':''}">Just open packs</button></div></div>
  <div class=drow>${st.mode==='draft'?`<label>Players <select id=dpl>${[2,3,4,5,6,7,8].map(x=>`<option ${x===st.players?'selected':''}>${x}</option>`).join('')}</select></label>`:''}
  <label>Packs <select id=dpk>${[1,2,3,4,5,6,8,10,12].map(x=>`<option ${x===st.packs?'selected':''}>${x}</option>`).join('')}</select></label>
  <label>Cards per pack <select id=dsz>${[8,10,12,14,15,16,18,20].map(x=>`<option ${x===st.size?'selected':''}>${x}</option>`).join('')}</select></label>
  <label><input type=checkbox id=dfl ${st.flip?'checked':''}> Card-back flip reveal</label>
  ${st.mode==='draft'?`<label>Pick timer <select id=dtm><option value=0>Off</option>${[30,45,60,75,90].map(x=>`<option value=${x} ${x===st.timer?'selected':''}>${x}s</option>`).join('')}</select></label>`:''}</div>
  <p class=mut style="font-size:13px;margin:.2rem 0">Cards available: <b style="color:var(--fg)">${P.length}</b> (${n('C')} common · ${n('U')} uncommon · ${n('R')} rare · ${n('M')} mythic). Each pack has ${st.size>=5?1:0} rare or mythic (about 1 in 8 is a mythic if you have any), ${st.size>=8?3:1} uncommon and ${Math.max(0,st.size-(st.size>=8?3:1)-(st.size>=5?1:0))} common, with the commons spread across the colours.</p>
  ${st.mode==='draft'?`<div class=mut style="font-size:13px">Set archetypes bots can aim for (more gold cards = stronger):</div><div class=darch>${arch.map(a=>`<span>${a.p.split('').map(x=>`{${x}}`).join('')} ${GUILD[a.p]} · ${a.g} gold</span>`).join('').replace(/\{([WUBRG])\}/g,(m,x)=>S(m))}</div>`:''}
  <div class=drender id=drender></div>
  <div class=drow><button class=dgo id=dgo ${P.length<4?'disabled':''}>${st.mode==='draft'?'Start draft':'Open packs'}</button>${P.length<4?'<span class=mut>This set needs a few more rated cards (common, uncommon, rare or mythic).</span>':''}</div></div>`;
  $('#dmode').querySelectorAll('button').forEach(b=>b.onclick=()=>{DR.cfg.mode=b.dataset.m;drSetup()});
  const bind=(id,k,f)=>{const e=$(id);if(e)e.onchange=()=>{DR.cfg[k]=f(e);drSetup()}};bind('#dpl','players',e=>+e.value);bind('#dpk','packs',e=>+e.value);bind('#dsz','size',e=>+e.value);bind('#dfl','flip',e=>e.checked);bind('#dtm','timer',e=>+e.value);
  $('#dgo').onclick=drStart;drRenderBox()}
function drArchStrengthFor(P){const m={};DPAIRS.forEach(p=>m[p]={p,g:0});P.forEach(c=>{if(c.colors.length===2){const k=COLS.split('').filter(x=>c.colors.includes(x)).join('');m[k].g++}});return DPAIRS.map(p=>m[p]).sort((a,b)=>b.g-a.g)}
function drStart(){DR.cards=drPool();if(DR.cards.length<4)return;drPrepPools();DR.uid=0;DR.round=0;DR.me={picks:[]};DR.opened=[];
  if(DR.cfg.mode==='draft')drNewBots();dealRound()}
function dealRound(){const P=DR.cfg.mode==='draft'?DR.cfg.players:1;DR.hands=Array.from({length:P},()=>drMakePack());DR.pick=0;DR.sel=null;DR.counted=false;DR.reveal=DR.cfg.flip;drPickView()}
function drHeader(){const c=DR.cfg;if(c.mode==='open'){const last=DR.round>=c.packs-1;return`<div class=dt>Booster pack #${DR.round+1} of ${c.packs}</div>${DR.revealed?`<button class=dgo id=dnext>${last?'Finish and see everything':'Open next pack'}</button>`:'<div>Opening…</div>'}<div class=mut style="font-size:13px">${DR.opened.length+(DR.counted?0:0)} cards opened so far</div>`}
  return`<div class=dt>Your Pack (${DR.hands[0].length})</div><div>Pack #${DR.round+1}, Pick #${DR.pick+1}</div>${c.timer?`<div id=dtime>⏱ ${DR.t}</div>`:''}<div>${DR.reveal&&!DR.revealed?'Opening…':'Pick a card'}</div>`}
function drBindHead(){const b=$('#dnext');if(b)b.onclick=()=>{DR.counted=false;DR.round++;if(DR.round>=DR.cfg.packs)return drResults();dealRound()}}
function drPickView(){drClear();DR.view='pick';const c=DR.cfg,hand=DR.hands[0],open=c.mode==='open';DR.revealed=!DR.reveal;DR.t=c.timer;
  $('#draftpanel').innerHTML=`<div class=dhead id=dhead>${drHeader()}<div class=dz><button id=dzm aria-label="Smaller cards">🔍−</button><input type=range id=dzr min=90 max=340 value=${c.cw} aria-label="Card size"><button id=dzp aria-label="Larger cards">🔍+</button><button id=dzf class="dsmall dgo" title="Fit the whole pack on screen">Fit</button></div></div>
  <div class=dgrid id=dgrid style="--cw:${c.cw}px">${hand.map((k,i)=>drFace(k,!DR.reveal,DR.reveal?'dealin':'').replace('class="mcw','style="animation-delay:'+(i*35)+'ms" class="mcw')).join('')}</div>
  <div class=dpickbar><button class=dgo id=dpickb ${open?'hidden':'hidden'}>Pick</button></div>
  ${open?'<div id=dopened></div>':'<div id=dpool></div>'}`;
  drBindHead();const grid=$('#dgrid');
  const size=(v,manual)=>{if(manual)DR.cfg.auto=false;DR.cfg.cw=v;grid.style.setProperty('--cw',v+'px');$('#dzr').value=v;drFit()};
  const fitAll=()=>{let cw=Math.min(300,Math.max(90,DR.cfg.cw>=300?300:300));size(cw);let n=0;while(n++<40&&cw>90){const r=grid.getBoundingClientRect();if(r.bottom<=window.innerHeight-(DR.cfg.mode==='open'?24:120))break;cw=Math.max(90,Math.floor(cw*.96));size(cw)}DR.autoCw=cw};
  if(DR.cfg.auto){if(DR.pick===0||!DR.autoCw||open)fitAll();else size(DR.autoCw)}else size(DR.cfg.cw);
  $('#dzr').oninput=e=>size(+e.target.value,true);$('#dzm').onclick=()=>size(Math.max(90,DR.cfg.cw-20),true);$('#dzp').onclick=()=>size(Math.min(340,DR.cfg.cw+20),true);$('#dzf').onclick=()=>{DR.cfg.auto=true;fitAll()};
  grid.querySelectorAll('.mcw').forEach(el=>{el.onclick=()=>{if(!DR.revealed)return;const k=hand.find(x=>x.uid==el.dataset.uid);if(open){drShow(k);return}
    if(DR.sel===el.dataset.uid){drPick(+el.dataset.uid);return}DR.sel=el.dataset.uid;grid.querySelectorAll('.mcw').forEach(x=>x.classList.toggle('sel',x===el));const b=$('#dpickb');b.hidden=false;b.textContent='Pick '+k.name}});
  $('#dpickb').onclick=()=>DR.sel&&drPick(+DR.sel);
  if(DR.reveal)drFlipAll(grid);else DR.revealed=true;
  if(open)drOpenedBar(DR.revealed);else{drPoolBar();drTimer()}}
function drFlipAll(grid){const els=[...grid.querySelectorAll('.mcw')];const hand=DR.hands[0];const rk={C:0,U:1,R:2,M:3};
  const order=els.map((e,i)=>({e,r:rk[hand[i].rar]})).sort((a,b)=>a.r-b.r||Math.random()-.5);let t=650;
  order.forEach(({e,r},i)=>{if(r>=2)t+=480;setTimeout(()=>{if(r===2)e.classList.add('glowR');if(r===3)e.classList.add('glowM');e.querySelector('.flipper').classList.add('up')},t);t+=r>=2?200:95});
  setTimeout(()=>{DR.revealed=true;if(DR.view==='pick'){drHead();if(DR.cfg.mode==='open')drOpenedBar(true);else drTimer()}},t+700)}
function drHead(){const hh=$('#dhead');if(!hh)return;const dz=hh.querySelector('.dz');hh.innerHTML=drHeader();hh.appendChild(dz);drBindHead()}
function drTimer(){drClear();const c=DR.cfg;if(!c.timer||c.mode!=='draft')return;DR.t=c.timer;const e=$('#dtime');if(e)e.textContent='⏱ '+DR.t;
  DR.tm=setInterval(()=>{if(!DR.revealed)return;DR.t--;const e=$('#dtime');if(e)e.textContent='⏱ '+DR.t;if(DR.t<=0){drClear();const h=DR.hands[0];const b=h.slice().sort((a,b)=>b.rate-a.rate)[0];if(b){drToast('Time! Auto-picked '+b.name);drPick(b.uid)}}},1000)}
function drPoolBar(){const el=$('#dpool');if(!el)return;const p=DR.me.picks;const open=DR.poolOpen;
  const cnt={};p.forEach(c=>{(c.colors.length?c.colors:['-']).forEach(x=>cnt[x]=(cnt[x]||0)+1)});
  el.innerHTML=`<div class=dpool><button id=dptog>Your picks (${p.length}) ${open?'▾':'▸'}</button> <span class=mut style="font-size:12.5px">${COLS.split('').map(x=>`${S('{'+x+'}')} ${cnt[x]||0}`).join('  ·  ')}</span>
  <div class=dbar>${COLS.split('').map(x=>`<i style="width:${p.length?(cnt[x]||0)/p.length*100:0}%;background:${CHEX[x]}"></i>`).join('')}</div>
  ${open?`<div class=dpcols>${['W','U','B','R','G','Gold','Other'].map(k=>{const l=p.filter(c=>k==='Gold'?c.colors.length>1:k==='Other'?(c.colors.length===0):(c.colors.length===1&&c.colors[0]===k)).sort((a,b)=>a.mv-b.mv);return`<div class=dpcol><h5>${k==='Gold'?'Multicolour':k==='Other'?'Colourless / land':DCNAME[k]} (${l.length})</h5>${l.map(drMini).join('')}</div>`}).join('')}</div>`:''}</div>`;
  $('#dptog').onclick=()=>{DR.poolOpen=!DR.poolOpen;drPoolBar()};el.querySelectorAll('.pk').forEach(x=>x.onclick=()=>drShow(DR.cards.find(c=>c.id==x.dataset.id)))}
function drPick(uid){if(!DR.revealed)return;const P=DR.hands.length,h=DR.hands[0],i=h.findIndex(c=>c.uid==uid);if(i<0)return;drClear();const card=h.splice(i,1)[0];DR.me.picks.push(card);
  for(let s=1;s<P;s++){const hand=DR.hands[s],bi=drBotChoose(DR.bots[s-1],hand),bc=hand.splice(bi,1)[0];if(bc)drBotTake(DR.bots[s-1],bc)}
  const dir=DR.round%2===0?1:-1,nh=new Array(P);for(let s=0;s<P;s++)nh[(s+dir+P)%P]=DR.hands[s];DR.hands=nh;DR.pick++;DR.sel=null;
  if(DR.hands[0].length===0){DR.round++;if(DR.round>=DR.cfg.packs)return drResults();return dealRound()}
  if(DR.hands[0].length===1){const last=DR.hands[0][0];drToast('Last card: '+last.name);return drPick(last.uid)}
  drPickView()}
function drOpenedBar(done){const el=$('#dopened');if(!el)return;
  if(done&&!DR.counted){DR.counted=true;DR.opened.push(...DR.hands[0]);drHead()}
  el.innerHTML=''}
function drTab(){const t=DR.tabs,p=DR.me.picks;let h='';
  if(DR.cfg.mode==='open'){return`<div class=dpcols>${['C','U','R','M'].reverse().map(r=>{const l=DR.opened.filter(c=>c.rar===r);return`<div class=dpcol><h5>${RANKN[r]} (${l.length})</h5>${l.map(drMini).join('')}</div>`}).join('')}</div>`}
  if(t==='picks')return`<div class=dpcols>${['W','U','B','R','G','Gold','Other'].map(k=>{const l=p.filter(c=>k==='Gold'?c.colors.length>1:k==='Other'?(c.colors.length===0):(c.colors.length===1&&c.colors[0]===k)).sort((a,b)=>a.mv-b.mv);return`<div class=dpcol><h5>${k==='Gold'?'Multicolour':k==='Other'?'Colourless / land':DCNAME[k]} (${l.length})</h5>${l.map(drMini).join('')}</div>`}).join('')}</div>`;
  if(t==='bots')return`<div class=dbots>${DR.bots.map(b=>{const d=drBuild(b.picks);return drDeckBox(b.name,d)}).join('')}</div>`;
  const d=drBuild(p);return drDeckBox('Suggested deck for you',d,true)}
function drDeckBox(title,d,mine){const cr=d.spells.filter(c=>c.creature).length,avg=(d.spells.reduce((a,c)=>a+c.mv,0)/Math.max(1,d.spells.length)).toFixed(2);
  const cv=[0,1,2,3,4,5,6].map(m=>d.spells.filter(c=>Math.min(6,c.mv)===m).length),mx=Math.max(1,...cv);
  const sorted=d.spells.slice().sort((a,b)=>a.mv-b.mv||a.name.localeCompare(b.name));
  return`<div class="glass dbot" style="${mine?'grid-column:1/-1;padding:1rem 1.3rem':''}"><h4>${esc(title)} · ${d.cols.map(x=>S('{'+x+'}')).join('')} ${esc(drGuild(d.cols))}</h4>
  <div class=mut style="font-size:12.5px">${cr} creatures · ${d.spells.length-cr} other spells · avg mana value ${avg} · lands: ${Object.entries(d.basics).filter(x=>x[1]).map(([x,k])=>k+' '+BASIC[x]).concat(d.nonb.map(c=>c.name)).join(', ')} · ${d.side} left in sideboard</div>
  <div class=dcurve>${cv.map((v,i)=>`<div><i style="height:${v/mx*60}px"></i>${i===6?'6+':i}</div>`).join('')}</div>
  <div class=${mine?'dpcols':''} style="${mine?'':'columns:1'}">${mine?[0,1,2].map(k=>`<div class=dpcol>${sorted.filter((_,i)=>i%3===k).map(drMini).join('')}</div>`).join(''):sorted.map(drMini).join('')}</div>
  ${mine?`<div class=drow><button class=dgo id=dcopy>Copy decklist</button></div>`:''}</div>`}
function drResults(){drClear();DR.view='results';const open=DR.cfg.mode==='open';DR.tabs=open?'open':DR.tabs==='open'?'deck':DR.tabs;
  const render=()=>{$('#draftpanel').innerHTML=`<div class="glass dset"><h2>${open?'Everything you opened':'Draft complete'}</h2><span class=mut>${open?DR.opened.length+' cards from '+DR.cfg.packs+' packs.':DR.me.picks.length+' cards picked.'}</span>
    ${open?'':`<div class=dtabs><button data-t=deck class="${DR.tabs==='deck'?'on':''}">Your deck</button><button data-t=picks class="${DR.tabs==='picks'?'on':''}">Your picks</button><button data-t=bots class="${DR.tabs==='bots'?'on':''}">Bot decks</button></div>`}
    <div id=dtab>${drTab()}</div>
    <div class=drow><button class=dgo id=dagain>${open?'Open more packs':'Draft again'}</button><button class=dgo id=dback style="background:transparent">Back to setup</button></div></div>`;
    $('#draftpanel').querySelectorAll('.dtabs button').forEach(b=>b.onclick=()=>{DR.tabs=b.dataset.t;render()});
    $('#draftpanel').querySelectorAll('.pk').forEach(x=>x.onclick=()=>drShow(DR.cards.find(c=>c.id==x.dataset.id)));
    $('#dagain').onclick=drStart;$('#dback').onclick=drSetup;
    const cp=$('#dcopy');if(cp)cp.onclick=async()=>{const t=drList(drBuild(DR.me.picks));try{await navigator.clipboard.writeText(t);drToast('Decklist copied')}catch(_){const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();try{document.execCommand('copy');drToast('Decklist copied')}catch(e){drToast('Could not copy')}a.remove()}}};
  render()}
/* ---- real card images, drawn by the person's own Magic Set Editor */
function drSrvSync(r){DR.render=r;const k=r.key||'';for(const [fk,u] of [...DR.imgs])if(u.startsWith('/api/render/img'))DR.imgs.delete(fk);
  (r.files||[]).forEach(f=>DR.imgs.set(drKey(f),'/api/render/img?f='+encodeURIComponent(f)+'&k='+k))}
async function drRenderPoll(){try{const r=await (await fetch('/api/render/status')).json();drSrvSync(r);drRenderBox();if(r.state!=='running'&&!r.browsing){clearInterval(DR.pollT);DR.pollT=null}}catch(e){}}
function drPollOn(){if(!DR.pollT)DR.pollT=setInterval(drRenderPoll,1200)}
async function drRenderStart(force,exe){let r;try{r=await (await fetch('/api/render/start',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({force:!!force,exe:exe||''})})).json()}catch(e){return}
  if(!r.state){alert(r.error||'Could not start');return}drSrvSync(r);drRenderBox();if(r.state==='running'||r.browsing)drPollOn()}
async function drConsent(allow){try{const r=await (await fetch('/api/render/consent',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({allow})})).json();DR.declined=!allow;drSrvSync(r);drRenderBox();if(r.state==='running')drPollOn()}catch(e){}}
async function drPair(){try{const r=await (await fetch('/api/render/browse',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'})).json();drSrvSync(r);drRenderBox();drPollOn()}catch(e){}}
function drRenderBox(){const el=$('#drender');if(!el)return;const r=DR.render||{},cards=DR.cards||drPool(),total=cards.length,m=cards.filter(c=>drImgFor(c)).length;
  const exe=r.exe?`<div class=mut style="font-size:12px;word-break:break-all;margin-top:.25rem">Magic Set Editor: ${esc(r.exe)}</div>`:'';
  const pair=lbl=>`<button class="dgo dsmall" id=dpair>${lbl}</button>`;let h;
  if(r.consent===false&&!DR.declined)h=`<h4>Link Magic Set Editor to MSECheck?</h4><div class=mut style="font-size:13px;line-height:1.5">To draw your cards exactly as they look in Magic Set Editor, MSECheck needs your permission to find the Magic Set Editor program on this computer and run it on a <b>copy</b> of your set. Nothing is uploaded, your set file is never changed, and the pictures stay on this computer. You can unlink it again at any time.</div><div class=drow><button class="dgo dsmall" id=dallow>Allow</button><button class="dgo dsmall" id=ddeny style="background:transparent">Not now</button></div>`;
  else if(r.consent===false)h=`<h4>Simple card style</h4><div class=mut style="font-size:13px">Cards are drawn in a simple style. Magic Set Editor isn't linked.</div><div class=drow><button class="dgo dsmall" id=dlink>Link Magic Set Editor…</button></div>`;
  else if(r.browsing)h=`<h4>Pick Magic Set Editor…</h4><div class=mut style="font-size:13px">A window opened. Choose <b>mse.exe</b> in your Magic Set Editor folder. You only need to do this once.</div><div class=dprog><i style="width:35%"></i></div>`;
  else if(r.state==='running'&&r.phase==='find')h=`<h4>Looking for Magic Set Editor on this computer…</h4><div class=mut style="font-size:13px">One moment. Nothing leaves your computer.</div><div class=dprog><i style="width:35%"></i></div>`;
  else if(r.state==='running')h=`<h4>Drawing your cards with Magic Set Editor…</h4><div class=mut style="font-size:13px">${r.done||0}${r.total?' of '+r.total:''} cards done. You can start now; cards that aren't ready yet are drawn simply. This only happens once for each version of the set.</div><div class=dprog><i style="width:${r.total?Math.min(100,(r.done||0)/r.total*100):10}%"></i></div>${exe}`;
  else if(r.state==='done'||m>0)h=`<h4>✓ Paired with Magic Set Editor</h4><div class=mut style="font-size:13px">Your cards look exactly as MSE draws them (${m} of ${total}).</div>${exe}<div class=drow>${pair('Change…')}<button class="dgo dsmall" id=drerun style="background:transparent">Draw them again</button><button class="dgo dsmall" id=dunlink style="background:transparent">Unlink</button></div>`;
  else if(r.state==='error'&&r.need==='exe')h=`<h4>Pair Magic Set Editor</h4><div class=mut style="font-size:13px">${esc(r.error||'')} Click the button and choose <b>mse.exe</b> in your Magic Set Editor folder. You only need to do this once; it's remembered.</div><div class=drow>${r.windows===false?`<input type=text id=dexe placeholder="/path/to/magicseteditor"><button class="dgo dsmall" id=dexego>Use this</button>`:pair('Pair Magic Set Editor')}</div>${r.error&&/too long|didn't draw|Couldn't run/.test(r.error)?exe:''}`;
  else if(r.state==='error')h=`<h4>Real card drawings aren't available</h4><div class=mut style="font-size:13px">${esc(r.error||'')} Cards are drawn in a simple style instead.</div>`;
  else h=`<h4>Card look</h4><div class=mut style="font-size:13px">Checking for Magic Set Editor on this computer…</div>`;
  el.innerHTML=h;
  const pb=$('#dpair');if(pb)pb.onclick=drPair;const al=$('#dallow');if(al)al.onclick=()=>drConsent(true);const dn=$('#ddeny');if(dn)dn.onclick=()=>{DR.declined=true;drRenderBox()};const lk=$('#dlink');if(lk)lk.onclick=()=>{DR.declined=false;drRenderBox()};const ul=$('#dunlink');if(ul)ul.onclick=()=>{if(confirm('Unlink Magic Set Editor? Cards go back to the simple style.'))drConsent(false)};const go=$('#dexego');if(go)go.onclick=()=>drRenderStart(true,$('#dexe').value);const rr=$('#drerun');if(rr)rr.onclick=()=>drRenderStart(true)}
/* ---- opening / closing the panel */
function drReset(){DR.on=false;drClear();clearInterval(DR.pollT);DR.pollT=null;$('#draftpanel').hidden=true;const b=$('#draftbtn');b.classList.remove('on');b.textContent='Draft';if(typeof chartMode!=='undefined'&&!chartMode)$('#filters').classList.remove('chartmode')}
function drOpen(){if(!D||D.mode==='text')return;DR.on=true;$('#hero').hidden=true;$('#dash').hidden=true;$('#draftpanel').hidden=false;const b=$('#draftbtn');b.classList.add('on');b.textContent='Back to cards';
  $('#filters').classList.add('chartmode');['#q','#sortwrap','#collapse'].forEach(x=>$(x).hidden=true);window.scrollTo(0,0);drSetup();drRenderStart(false)}
$('#draftbtn').onclick=()=>DR.on?showDash():drOpen();
addEventListener('keydown',e=>{if(!DR.on||DR.view!=='pick'||DR.cfg.mode!=='draft')return;if(e.key==='Enter'&&DR.sel){e.preventDefault();drPick(+DR.sel)}});
addEventListener('resize',()=>{if(DR.on)drFit()});
"""


import json as _json
from .mana_data import ICONS as _ICONS

JS = JS.replace("__MANA__", _json.dumps({k: "".join(_ICONS[k]) for k in "WUBRG"}))
