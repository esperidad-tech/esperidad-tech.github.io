/* donne à Blender : le plan, et la hauteur du sol à chaque point demandé */
const V=require('./plan.js'),fs=require('fs');
const q=JSON.parse(fs.readFileSync(0,'utf8'));
if(q.plan){console.log(JSON.stringify({lieux:V.LIEUX,dehors:V.DEHORS,voies:V.VOIES.map(v=>({...v})),place:V.PLACE,lavoir:V.LAVOIR,pont:V.PONT,riv:V.RIV.map((p,i)=>[p[0],p[1],V.eau(i/(V.RIV.length-1))])}))}
else console.log(JSON.stringify(q.pts.map(p=>{const r=V.riv(p[0],p[1]);return[+V.sol(p[0],p[1]).toFixed(3),+r.d.toFixed(2)]})));
