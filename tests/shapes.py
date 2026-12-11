from pathlib import Path
PAGE=Path(__file__).resolve().parent.parent/'index.html'
import re
h=open(PAGE).read()
js=re.findall(r'<script>\n(\{.*?\n\})\n</script>',h,re.S)[-1]
geo=js[:js.index('/* state */')].lstrip('{')
st=js[js.index('/* state */'):js.index('/* render */')]
norm=re.search(r'function norm\(s\)\{.*?return s\}',st,re.S).group(0)
open('/tmp/shp.js','w').write("globalThis.matchMedia=()=>({matches:false});\n"+geo+"\nfunction clampType(L){for(const[k,[,a,b,st]]of Object.entries(TY[L.type].p)){L[k]=clamp(+L[k],a,b);if(st===1)L[k]=Math.round(L[k])}return L}\n"+norm+r"""
const fs=require('fs');const bad=o=>/NaN|undefined|Infinity/.test(o);
const types=['lattice','gem','arch','leaf','spiral','scallop','zigzag','beads','braid'];
const radii={lattice:[150,460],gem:[250,440],arch:[200,470],leaf:[160,460],spiral:[100,470],scallop:[300,440],zigzag:[300,420],beads:[260,440],braid:[330,430]};
types.forEach((t,i)=>{const L=clampType({...LDEF,type:t,r0:radii[t][0],r1:radii[t][1],...TY[t].def,fill:'tint',col:1});const s=norm({N:8,pal:'red',hand:0,guides:false,center:{type:'none'},layers:[L]});const o=build(s,{});if(bad(o))console.log('BAD',t);
fs.writeFileSync('/tmp/t'+i+'.svg','<svg xmlns="http://www.w3.org/2000/svg" width="300" height="300" viewBox="-520 -520 1040 1040">'+o+'</svg>');
for(const N of[3,5,24])for(const m of[{},{tw:.6,hand:.5},{wv:.5},{alt:1},{ec:2},{jt:.6}]){const s2=norm({N,hand:m.hand||0,layers:[{...L,...m}],center:{type:'none'}});if(bad(build(s2,{})))console.log('BAD',t,N,JSON.stringify(m))}});
const combo=norm({N:12,pal:'sketch',hand:.25,guides:false,center:{type:'gem'==='x'?'none':'star',size:70,depth:2,fill:'knock'},layers:[
 clampType({...LDEF,type:'braid',r0:440,r1:480,n:2,m:1,w:.5}),clampType({...LDEF,type:'arch',r0:170,r1:430,w:.8,n:2,m:1,sk:.45,bow:.5,fill:'knock'}),
 clampType({...LDEF,type:'leaf',r0:120,r1:300,w:.7,n:4,bow:.3,off:true,fill:'knock'}),clampType({...LDEF,type:'beads',r0:455,r1:455,n:2,m:1,w:.6,off:true,fill:'knock'}),clampType({...LDEF,type:'zigzag',r0:95,r1:125,n:1,m:1})]});
fs.writeFileSync('/tmp/t9.svg','<svg xmlns="http://www.w3.org/2000/svg" width="300" height="300" viewBox="-520 -520 1040 1040">'+build(combo,{})+'</svg>');console.log('done',bad(build(combo,{}))?'BAD':'');
""")
