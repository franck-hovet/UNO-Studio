const {JSDOM,VirtualConsole}=require('jsdom'); const fs=require('fs'), path=require('path');
const root=require('path').resolve(__dirname,'../web')+'/';
const vc=new VirtualConsole(); const errs=[]; vc.on('jsdomError',e=>errs.push(e.message+' '+(e.detail&&e.detail.stack||'').split('\n')[1])); vc.on('error',e=>errs.push('console.error '+e));
const dom=new JSDOM(fs.readFileSync(root+'index.html','utf8'),{url:'file://'+root+'index.html',runScripts:'dangerously',resources:'usable',virtualConsole:vc,pretendToBeVisual:true,
 beforeParse(w){ w.matchMedia=w.matchMedia||(()=>({matches:false})); w.SVGElement.prototype.getTotalLength=()=>100; w.SVGElement.prototype.getPointAtLength=()=>({x:0,y:0}); w.SVGElement.prototype.setPointerCapture=()=>{}; w.SVGElement.prototype.releasePointerCapture=()=>{}; w.HTMLElement.prototype.setPointerCapture=()=>{}; }});
dom.window.addEventListener('load',()=>setTimeout(()=>{
  const w=dom.window, U=w.UnoStudio, d=w.document;
  console.log('erreurs au chargement:',errs.length, errs.slice(0,3));
  console.log('blocs de la bibliothèque:', d.querySelectorAll('#lib-list .item').length, '| nœuds:', U.editor.nodes.length,'| liaisons:',U.editor.wires.length);
  console.log(d.querySelector('#code').textContent.split('\n').slice(0,6).join(' | '));
  // clic-clic : ajouter 2 blocs et les relier
  const e=U.editor; const a=e.addNode('Attendre','delay','TEMPS',null,'',[100,400]); const b=e.addNode('Lire un bouton','button','ENTRÉES',null,'',[400,400]);
  e._clickConnectNode(a); e._clickConnectNode(b); console.log('liaisons après clic-clic:',e.wires.length);
  // sérialisation aller-retour
  const s=JSON.stringify(U.serialize()); U.restore(JSON.parse(s)); console.log('aller-retour: nœuds',e.nodes.length,'liaisons',e.wires.length, 'code identique:', U.generate()===U.generate());
  // RÉPÉTER
  const r=e.addNode('RÉPÉTER','repeat','LOGIQUE',null,'',[100,600]); const x=e.addNode('Attendre','delay','TEMPS',null,'',[400,600]); e.connect(r,x);
  e.toggleRepeatEdit(r); e.selected.add(x); e.finishRepeatSelection(true); console.log('groupe répéter:',e.repeatGroups.get(r).size, U.generate().includes('for (int repetition_'));
  console.log('erreurs finales:',errs.length, errs.slice(0,3)); process.exit(0);
},300));
