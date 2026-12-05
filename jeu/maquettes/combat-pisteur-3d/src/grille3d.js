/* ---- la grille pour trouver son chemin (les golems) : les cases loin des murs et des obstacles (plan vert de Romain) ---- */
/* (4 décembre : des cases plus fines, 0,35 pas au lieu de 0,5 : les passages étroits du plan vert de Romain restent ouverts) */
const CEL=0.25,GW=Math.round(RW/CEL),GH=Math.round(RD/CEL);   // (le 4 décembre au soir : 0,25 — entre le pilier et la caisse du bas, le rôdeur ne trouvait pas le passage)
/* (4 décembre) une grille par carrure : un golem large (le colosse, le bélier…) ne cherche plus à passer là où il ne tient pas ;
   avant, tous prenaient celle du rôdeur (0,42 pas des murs) et les gros restaient coincés en poussant contre les objets */
const MARGES=[0.42,0.52,0.58,0.65,1.08],GRILLES=MARGES.map(()=>new Uint8Array(GW*GH));
let bloque=GRILLES[0];
const dur=new Uint8Array(GW*GH);   /* (dur : la case est DANS un mur ou un obstacle, pas seulement trop près) */
function classeDe(g){const r=g.r||0.4;return r<=0.42?0:r<=0.5?1:r<=0.56?2:r<=0.63?3:4;}
function grilleDe(g){bloque=GRILLES[classeDe(g)];}
const DIRS=[[1,0,1],[-1,0,1],[0,1,1],[0,-1,1],[1,1,1.414],[1,-1,1.414],[-1,1,1.414],[-1,-1,1.414]];
let cachettes=[],RONDES=[];
/* (4 décembre au soir) une case est libre si un de ses points l'est (le milieu d'abord, puis huit autres) ; le golem vise ce point-là.
   Un passage en biais entre deux objets (le muret et la caisse du bas : 0,5 pas de marge au mieux) passait entre les milieux des cases. */
const SOUS=[[0,0],[-0.3,-0.3],[0.3,-0.3],[-0.3,0.3],[0.3,0.3],[0,-0.4],[0,0.4],[-0.4,0],[0.4,0]];
const PTX=MARGES.map(()=>new Float32Array(GW*GH)),PTY=MARGES.map(()=>new Float32Array(GW*GH)),CLASSE_DE=new Map(GRILLES.map((G_,c)=>[G_,c]));
function ptCel(n){const c=CLASSE_DE.get(bloque);return c==null?[((n%GW)+0.5)*CEL,(((n/GW)|0)+0.5)*CEL]:[PTX[c][n],PTY[c][n]];}
function majGrille(){
  for(let j=0;j<GH;j++)for(let i=0;i<GW;i++){
    const x=(i+0.5)*CEL,y=(j+0.5)*CEL,n=j*GW+i;
    dur[n]=horsSalle(x,y,0.06)||obsEn(x,y,0.06,false)?1:0;
    let k0=0;
    MARGES.forEach((m,c)=>{
      let libre=false;
      if(!dur[n])for(let k=k0;k<SOUS.length;k++){const xx=x+SOUS[k][0]*CEL,yy=y+SOUS[k][1]*CEL,mm=c===0?(serre(xx,yy)||m):m;   /* (les passages serrés : src/monde3d.js) */
        if(!horsSalle(xx,yy,mm)&&!obsEn(xx,yy,mm,false)){libre=true;PTX[c][n]=xx;PTY[c][n]=yy;k0=k;break;}}
      if(!libre)k0=SOUS.length;   /* (plus large : pas libre non plus) */
      GRILLES[c][n]=libre?0:1;
    });
  }
  bloque=GRILLES[0];
  /* les cachettes : les coins libres collés aux obstacles */
  cachettes=[];
  for(const o of OBS){
    if(o.fond)continue;
    const pts=o.c?[[o.r+0.75,0],[-o.r-0.75,0],[0,o.r+0.75],[0,-o.r-0.75]]:[[o.w/2+0.75,0],[-o.w/2-0.75,0],[0,o.d/2+0.75],[0,-o.d/2-0.75]];
    for(const [dx,dy] of pts){const x=o.x+dx,y=o.y+dy;if(!horsSalle(x,y,0.5)&&!bloque[cel(x,y)])cachettes.push({x,y,o});}
  }
  RONDES=MO.rondes.filter(q=>!bloque[cel(q[0],q[1])]).map(q=>({x:q[0],y:q[1]}));
}

/* ---- (4 décembre, Romain : « quand je contournais une caisse, ils arrivaient pas à me suivre ») ----
   En chasse, un golem allait tout droit vers le Pisteur (comme dans la salle 2D, faite de blocs simples) et glissait contre ce qui le
   gênait. Dans la salle peinte, il restait collé derrière une caisse. Maintenant : tout droit si la voie est libre, sinon il suit le
   chemin (le même pour tous, refait quand le Pisteur bouge), en coupant au plus court dès qu'il voit plus loin. Ses règles ne changent pas. */
function voieLibre(x0,y0,x1,y1,m){const d=hyp(x1-x0,y1-y0),n=Math.max(1,Math.ceil(d/0.2));for(let k=1;k<=n;k++){const u=k/n,x=x0+(x1-x0)*u,y=y0+(y1-y0)*u,mm=m<=0.34?Math.min(m,serre(x,y)||m):m;if(horsSalle(x,y,mm)||obsEn(x,y,mm,false))return false;}return true;}
const chPs=MARGES.map(()=>({D:null,x:-99,y:-99,t:-9}));
function suivreP(g,v,dt){grilleDe(g);try{suivreP0(g,v,dt);}finally{bloque=GRILLES[0];}}
function suivreP0(g,v,dt){
  const m=Math.min(g.r,1.0)*0.8;
  if(window.__toutDroit){allerVers(g,P.x,P.y,v,dt);return;}   /* (pour les essais : comme avant le 4 décembre) */
  if(voieLibre(g.x,g.y,P.x,P.y,m)){allerVers(g,P.x,P.y,v,dt);return;}
  const C=chPs[classeDe(g)];if(!C.D||hyp(P.x-C.x,P.y-C.y)>0.35||tReel-C.t>0.6){C.D=champ(P.x,P.y);C.x=P.x;C.y=P.y;C.t=tReel;}const chP=C.D;
  let c=cel(g.x,g.y),tx=null,ty=null;
  for(let k=0;k<10;k++){
    const q=pasVers({x:((c%GW)+0.5)*CEL,y:(((c/GW)|0)+0.5)*CEL},chP),n=cel(q[0],q[1]);if(n===c)break;c=n;
    if(k===0||voieLibre(g.x,g.y,q[0],q[1],m)){tx=q[0];ty=q[1];}else break;
  }
  if(tx===null){allerVers(g,P.x,P.y,v,dt);return;}
  allerVers(g,tx,ty,v,dt);
}
