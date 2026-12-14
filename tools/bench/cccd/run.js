// node run.js CORE.js N [levels] [kinds]  -> độ chính xác từng mục
const fs=require('fs'),vm=require('vm');const {createCanvas}=require(process.env.CANVAS_PATH || 'canvas');
const G=require('./gen.js');
const coreFile=process.argv[2], N=+(process.argv[3]||10), LV=(process.argv[4]||'easy,medium,hard').split(','), KD=(process.argv[5]||'chip,cc').split(',');
const ctx={console:{log(){},warn(){},error(){}},setTimeout,clearTimeout,Math,Date,performance,atob,btoa,TextDecoder,TextEncoder,URL,Blob,Response,
 document:{createElement:()=>createCanvas(1,1),getElementById:()=>null,querySelector:()=>null,querySelectorAll:()=>[],addEventListener(){},scripts:[],body:{}},navigator:{userAgent:'node'},localStorage:{getItem:()=>null,setItem(){}},location:{href:'',origin:'',pathname:''},addEventListener(){},matchMedia:()=>({matches:false,addEventListener(){}})};
ctx.window=ctx;ctx.globalThis=ctx;ctx.self=ctx;vm.createContext(ctx);
vm.runInContext(fs.readFileSync(coreFile,'utf8'),ctx);
const T=ctx.__T;
const norm=s=>String(s||'').normalize('NFC').toLowerCase().replace(/[’`]/g,"'").replace(/\s+/g,' ').replace(/\s*,\s*/g,', ').trim();
const FIELDS=['cccd','nameVN','dob','gender','issueDate','expiryDate','origin','address'];
(async()=>{
 const tot={},ok={},fails=[];let t0=Date.now();
 for(const lv of LV)for(const kind of KD)for(let i=0;i<N;i++){
  const seed=1000*(LV.indexOf(lv)+1)+100*(KD.indexOf(kind)+1)+i;
  const cs=await G.makeCase(seed,kind,lv),p=cs.truth;
  const rf=await T.CardReader.analyze(cs.front,null,{side:'front'}),rb=await T.CardReader.analyze(cs.back,null,{side:'back'});
  const m=T.CardReader.merge([rf,rb])||{};
  const want={cccd:p.cccd,nameVN:p.nameVN,dob:p.dob,gender:p.gender,issueDate:p.iss,expiryDate:p.exp==='KTH'?null:p.exp,origin:p.origin,address:p.address};
  for(const f of FIELDS){
    let w=want[f], g=m[f];
    if(f==='expiryDate'&&w===null){ w='KTH'; g=(g&&/^(KTH|kh[oô]ng|99)/i.test(String(g)))||g==='KTH'?'KTH':g; if(T.computeExpiry && !g) g=''; }
    const key=lv+'/'+kind+'/'+f; tot[key]=(tot[key]||0)+1;
    const good = f==='nameVN'||f==='origin'||f==='address' ? norm(g)===norm(w) : String(g||'')===String(w);
    if(good) ok[key]=(ok[key]||0)+1; else fails.push({seed,lv,kind,f,want:w,got:g||''});
  }
 }
 const byF={};for(const k in tot){const f=k.split('/')[2];byF[f]=byF[f]||[0,0];byF[f][0]+=ok[k]||0;byF[f][1]+=tot[k];}
 const byL={};for(const k in tot){const l=k.split('/').slice(0,2).join('/');byL[l]=byL[l]||[0,0];byL[l][0]+=ok[k]||0;byL[l][1]+=tot[k];}
 let a=0,b=0;for(const k in byF){a+=byF[k][0];b+=byF[k][1];}
 console.log(JSON.stringify({all:`${a}/${b} = ${(100*a/b).toFixed(1)}%`,byField:Object.fromEntries(Object.entries(byF).map(([k,v])=>[k,`${v[0]}/${v[1]}`])),byLevel:Object.fromEntries(Object.entries(byL).map(([k,v])=>[k,`${v[0]}/${v[1]}`])),sec:((Date.now()-t0)/1000).toFixed(0)}));
 fs.writeFileSync(process.argv[6]||'/tmp/ob_fails.json',JSON.stringify(fails,null,1));
})().catch(e=>console.error('ERR',e.stack));
