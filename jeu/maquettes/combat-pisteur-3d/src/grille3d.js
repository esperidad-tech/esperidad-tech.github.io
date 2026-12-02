/* ---- la grille pour trouver son chemin (les golems) : les cases loin des murs et des obstacles (plan vert de Romain) ---- */
const CEL=0.5,GW=Math.round(RW/CEL),GH=Math.round(RD/CEL);
const bloque=new Uint8Array(GW*GH);
const DIRS=[[1,0,1],[-1,0,1],[0,1,1],[0,-1,1],[1,1,1.414],[1,-1,1.414],[-1,1,1.414],[-1,-1,1.414]];
let cachettes=[],RONDES=[];
function majGrille(){
  for(let j=0;j<GH;j++)for(let i=0;i<GW;i++){
    const x=(i+0.5)*CEL,y=(j+0.5)*CEL;let b=horsSalle(x,y,0.42)?1:0;
    if(!b&&obsEn(x,y,0.42,false))b=1;bloque[j*GW+i]=b;
  }
  /* les cachettes : les coins libres collés aux obstacles */
  cachettes=[];
  for(const o of OBS){
    if(o.fond)continue;
    const pts=o.c?[[o.r+0.75,0],[-o.r-0.75,0],[0,o.r+0.75],[0,-o.r-0.75]]:[[o.w/2+0.75,0],[-o.w/2-0.75,0],[0,o.d/2+0.75],[0,-o.d/2-0.75]];
    for(const [dx,dy] of pts){const x=o.x+dx,y=o.y+dy;if(!horsSalle(x,y,0.5)&&!bloque[cel(x,y)])cachettes.push({x,y,o});}
  }
  RONDES=MO.rondes.filter(q=>!bloque[cel(q[0],q[1])]).map(q=>({x:q[0],y:q[1]}));
}
