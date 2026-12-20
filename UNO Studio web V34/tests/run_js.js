const fs=require('fs');
globalThis.window=globalThis;
require('../web/js/blocks-data.js');
const {CodeGenerator,normalizedParams,nodeHeight}=require('../web/js/codegen.js');
const scs=JSON.parse(fs.readFileSync('scenarios.json','utf8'));
const out=[];
for(const sc of scs){
  try{
    const ns=sc.nodes.map((d,i)=>({uid:'U'+i,kind:d.kind,title:d.title,cat:d.cat,p:normalizedParams(d.kind,d.params),code:d.code||'',x:d.x,y:d.y}));
    let wires=[];
    for(const c of sc.connections){
      const a=ns[c.a], b=ns[c.b];
      const branch=c.branch==='out'?'out':c.branch;
      if((branch==='oui'||branch==='non')&&a.kind!=='if_else') continue; // pas de prise
      wires=wires.filter(w=>!(w.from===a&&w.branch===branch)&&!(w.to===b));
      wires.push({from:a,branch,to:b});
    }
    const rg=new Map();
    for(const g of sc.repeat_groups){ const r=ns[g.repeat_index]; if(r) rg.set(r,new Set(g.group_indexes.map(i=>ns[i]))); }
    const G={nodes:ns.slice().reverse(),wires,repeatGroups:rg,selected:new Set(),integrated:{}};
    out.push({ok:true,code:new CodeGenerator(G).generate()});
  }catch(e){out.push({ok:false,err:String(e.stack||e).slice(0,300)});}
}
fs.writeFileSync('js_out.json',JSON.stringify(out));
console.log('JS done',out.length,out.filter(o=>!o.ok).length,'erreurs JS');
