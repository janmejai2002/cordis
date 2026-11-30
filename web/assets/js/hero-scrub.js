/* Cordis Baked 3D Hero Scrub Controller (<=5KB, zero-dep, UMD+ESM-safe) */
(function(r,f){const a=f();if(typeof module==="object"&&module.exports)module.exports=a;r.CordisHeroScrub=a;})(typeof globalThis!=="undefined"?globalThis:this,function(){
  "use strict";
  let lastStage=null;
  const clamp=(v,a,b)=>(v<a?a:v>b?b:v);
  const frameUrl=(t,i)=>String(t||"assets/3d/bench/frame-{i}.webp").replace("{i}",String(clamp(Math.round(i),0,999)).padStart(3,"0"));
  function computeScrollProgress(s,w){
    const r=s.getBoundingClientRect(),vh=w.innerHeight||(w.document&&w.document.documentElement.clientHeight)||800,sp=vh+r.height;
    return sp<=0?0:clamp((vh-r.top)/sp,0,1);
  }
  function setMode(m,el){
    const s=el||lastStage;if(!s||!s.classList)return;
    const v=m==="verified";s.classList.toggle("is-tampered",!v);s.classList.toggle("is-verified",v);
  }
  function draw(ctx,c,im){
    if(!ctx||!im||!im.naturalWidth||!im.naturalHeight)return false;
    if(c.width!==im.naturalWidth||c.height!==im.naturalHeight){c.width=im.naturalWidth;c.height=im.naturalHeight;}
    ctx.drawImage(im,0,0,c.width,c.height);return true;
  }
  function initScrollScrub(o={}){
    const st=o.stage,c=o.canvas,N=Number.isFinite(o.frames)&&o.frames>0?Math.floor(o.frames):48,path=o.path||"assets/3d/bench/frame-{i}.webp";
    const onF=typeof o.onFrame==="function"?o.onFrame:null,w=o.window||(typeof window!=="undefined"?window:null),d=w?w.document:null;
    if(!st)return null;lastStage=st;
    const ctx=c&&c.getContext?c.getContext("2d",{alpha:false}):null,mm=w&&w.matchMedia?w.matchMedia.bind(w):null;
    const posterOnly=!ctx||Boolean(mm&&(mm("(prefers-reduced-motion: reduce)").matches||mm("(max-width: 900px)").matches));
    const drawPoster=()=>{
      if(!ctx||!o.poster)return;let p=o.poster;
      if(typeof p==="string"){const im=new w.Image();im.decoding="async";im.src=p;p=im;}
      else if(p.tagName!=="IMG")p=p.querySelector?p.querySelector("img"):null;
      if(!p)return;if(p.complete&&p.naturalWidth>0)draw(ctx,c,p);else p.addEventListener("load",()=>draw(ctx,c,p),{once:true});
    };
    if(posterOnly){
      st.classList.add("is-poster-only");drawPoster();
      return{mode:"poster",setMode:m=>setMode(m,st),destroy(){},getLoadedCount:()=>0,getCurrentFrame:()=>0};
    }
    const cache=new Array(N);let cur=0,last=-1,raf=0,idle=0,inV=true,dead=false;
    const paused=()=>dead||!inV||Boolean(d&&d.visibilityState==="hidden");
    const rIC=w.requestIdleCallback?fn=>w.requestIdleCallback(fn,{timeout:250}):fn=>w.setTimeout(()=>fn({timeRemaining:()=>8}),32);
    const cIC=w.cancelIdleCallback?w.cancelIdleCallback.bind(w):w.clearTimeout.bind(w);
    const load=(i,imm)=>{
      if(i<0||i>=N||cache[i]){if(cache[i]&&cache[i].ready&&i===cur)req();return;}
      const im=new w.Image();im.decoding="async";if("fetchPriority"in im)im.fetchPriority="low";
      const e=(cache[i]={img:im,ready:false}),done=()=>{e.ready=true;if(!paused()&&(i===cur||(imm&&last<0)))req();};
      im.onload=()=>(im.decode?im.decode().then(done,done):done());im.src=frameUrl(path,i);
    };
    const pump=dl=>{
      idle=0;if(paused())return;const hi=Math.min(N-1,cur+6);
      for(let i=cur+1;i<=hi;i++)if(!cache[i]){load(i,false);if(dl&&dl.timeRemaining&&dl.timeRemaining()<=1)break;}
      for(let i=cur+1;i<=hi;i++)if(!cache[i]){idle=rIC(pump);break;}
    };
    const req=()=>{if(!raf&&!paused())raf=w.requestAnimationFrame(tick);};
    function tick(){
      raf=0;if(paused())return;
      cur=clamp(Math.round(computeScrollProgress(st,w)*(N-1)),0,N-1);
      const e=cache[cur];
      if(e&&e.ready&&last!==cur&&draw(ctx,c,e.img)){last=cur;if(onF)onF(cur,N);}else if(!e||!e.ready)load(cur,true);
      if(!idle)idle=rIC(pump);
    }
    const onVis=()=>{if(paused()){if(raf){w.cancelAnimationFrame(raf);raf=0;}if(idle){cIC(idle);idle=0;}}else req();};
    const obs=w.IntersectionObserver?new w.IntersectionObserver(es=>{inV=Boolean(es[0]&&es[0].isIntersecting);onVis();}):null;
    if(obs)obs.observe(st);
    const onSc=()=>{if(!paused())req();};
    w.addEventListener("scroll",onSc,{passive:true});w.addEventListener("resize",onSc,{passive:true});
    if(d)d.addEventListener("visibilitychange",onVis);
    drawPoster();cur=clamp(Math.round(computeScrollProgress(st,w)*(N-1)),0,N-1);
    load(0,true);if(cur!==0)load(cur,true);if(!idle)idle=rIC(pump);
    return{
      mode:"scrub",setMode:m=>setMode(m,st),getCurrentFrame:()=>cur,
      getLoadedCount:()=>cache.reduce((n,e)=>n+(e&&e.ready?1:0),0),
      destroy(){dead=true;if(raf)w.cancelAnimationFrame(raf);if(idle)cIC(idle);if(obs)obs.disconnect();w.removeEventListener("scroll",onSc);w.removeEventListener("resize",onSc);if(d)d.removeEventListener("visibilitychange",onVis);}
    };
  }
  return{initScrollScrub,computeScrollProgress,frameUrl,setMode};
});
