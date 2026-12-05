/* ======================= la salle peinte de Romain (combat du Pisteur en 3D, 2 décembre) =======================
   Les règles du combat ne changent pas (combat-pisteur/src) : seule la salle change. Ses obstacles, ses murs, ses routes viennent du
   plan vert de Romain (outils/salle-pisteur/generer.py → site/pisteur/monde.json et champs.png, recopiés dans ce fichier par
   construire.py). Coordonnées du jeu : X = x de la salle + MO.dx (la salle commence à 0,2), Y = y.
   - les murs : tout ce qui n'est ni son vert ni un trou de son vert ; « champ du mur » = la distance au bord (au dixième de pas) ;
   - les obstacles : un par trou du vert (le pilier du fond à gauche et sa caisse : deux) ; « champ des obstacles » = la distance au plus
     proche, et lequel c'est ;
   - le Pisteur, lui, marche AU PIXEL PRÈS sur le vert de Romain (SOL3, lu par la vue 3D dans pisteur/sol.png). */
const MO=MONDE_DATA,DX=MO.dx,CPAS=MO.cpas,CNX=MO.cnx,CNY=MO.cny,CX0=MO.x0,CY0=MO.y0;
const CH_MUR=decoder(MO.mur),CH_OBS=decoder(MO.dobs),CH_ID=decoder(MO.idobs),CH_VERT=decoder(MO.vert);
function decoder(b){const t=atob(b),u=new Uint8Array(t.length);for(let i=0;i<t.length;i++)u[i]=t.charCodeAt(i);return u;}
function kCase(x,y){const i=Math.floor((x-CX0)/CPAS),j=Math.floor((y-CY0)/CPAS);return i<0||j<0||i>=CNX||j>=CNY?-1:j*CNX+i;}
function dMur(x,y){const k=kCase(x,y);return k<0?0:CH_MUR[k]/100;}
function dObs(x,y){const k=kCase(x,y);return k<0?9:CH_OBS[k]/100;}
function idObs(x,y){const k=kCase(x,y);return k<0?0:CH_ID[k];}
function dVert(x,y){const k=kCase(x,y);return k<0?0:CH_VERT[k]/100;}   /* (la distance au bord du vert de Romain, là où le Pisteur pose les pieds) */
const OBS0=MO.obs.map(o=>Object.assign({},o));
let OBS=[],nuages=[];
/* (champ : un trou du plan vert ; sinon, comme avant : un rond ou un rectangle — la dalle plantée du porte-dalle) */
function dansObs(x,y,o,m){
  if(o.champ){const k=kCase(x,y);return k>=0&&CH_ID[k]===o.i+1&&CH_OBS[k]/100<m+0.05;}
  return o.c?hyp(x-o.x,y-o.y)<o.r+m:(Math.abs(x-o.x)<o.w/2+m&&Math.abs(y-o.y)<o.d/2+m);
}
function horsSalle(x,y,r){return dMur(x,y)<=r;}
/* le Pisteur : son vert, au pixel près (en l'air : le vert et ce qu'on saute) */
/* (4 décembre, Romain : « il est bloqué par les murs, mais son corps passe à travers ») : à pied, son corps tient aussi dans le vert —
   le milieu de ses pieds reste à MARGE_P du bord (son épaule, sa dague) ; en l'air, il passe tout ce qui se saute */
const MARGE_P=0.35;   // (le 4 décembre : 0,2 → 0,35, Romain : « augmenter la hitbox » ; le vert reste d’un seul tenant)
function solOk(x,y,enLair){const S=window.SOL3;if(!S)return dMur(x,y)>0.3&&dObs(x,y)>0.3;return enLair?(S.marche(x-DX,y)||S.saute(x-DX,y)):S.marche(x-DX,y)&&dVert(x,y)>=MARGE_P;}
function versValide(e,enLair){
  if(solOk(e.x,e.y,enLair)){e.vx3=e.x;e.vy3=e.y;return null;}
  const ox=e.vx3!=null?e.vx3:e.x,oy=e.vy3!=null?e.vy3:e.y;
  if(hyp(e.x-ox,e.y-oy)<0.6){                                  /* un petit pas contre le bord : il glisse le long */
    if(solOk(e.x,oy,enLair)){e.y=oy;e.vx3=e.x;e.vy3=e.y;return 'mur';}
    if(solOk(ox,e.y,enLair)){e.x=ox;e.vx3=e.x;e.vy3=e.y;return 'mur';}
  }
  for(let r=0.08;r<1.6;r+=0.08)for(let k=0;k<16;k++){const a=k/16*TAU,x=e.x+Math.cos(a)*r,y=e.y+Math.sin(a)*r;if(solOk(x,y,enLair)){e.x=x;e.y=y;e.vx3=x;e.vy3=y;return 'mur';}}
  e.x=ox;e.y=oy;return 'mur';
}
/* pousser hors des obstacles et des murs (les golems) ; le Pisteur, lui, reste sur le vert */
function gradChamp(f,x,y){const h=0.12;let gx=f(x+h,y)-f(x-h,y),gy=f(x,y+h)-f(x,y-h),n=hyp(gx,gy);
  if(n<1e-6){let b=-1,bx=0,by=0;for(let k=0;k<12;k++){const a=k/12*TAU,v=f(x+Math.cos(a)*0.3,y+Math.sin(a)*0.3);if(v>b){b=v;bx=Math.cos(a);by=Math.sin(a);}}return [bx,by];}
  return [gx/n,gy/n];}
/* (5 décembre, Romain : « sur la caisse de gauche, le chien ne peut pas faire le tour de la caisse ») Le Pisteur se glisse entre le coin
   de la caisse de gauche et le coin de la jardinière (un demi-pas de large) ; le rôdeur, lui, était repoussé : il devait refaire tout le
   tour par l'autre côté, et le Pisteur tournait autour de la caisse sans risque. Dans ces passages serrés, les petits golems (le rôdeur,
   le javelot…) se font plus minces : [x0, x1, y0, y1, leur rayon là]. */
const SERRES=[[10.95,12.15,18.15,19.15,0.24]];
function serre(x,y){for(const z of SERRES)if(x>z[0]&&x<z[1]&&y>z[2]&&y<z[3])return z[4];return 0;}
function pousserHors(e,r,seulHauts){
  if(e===P)return versValide(e,!!seulHauts);
  if(r<=0.42){const z=serre(e.x,e.y);if(z)r=Math.min(r,z);}
  let heurt=null;
  for(let k=0;k<3;k++){
    const d=dObs(e.x,e.y),id=idObs(e.x,e.y);if(!id||d>=r)break;
    const o=OBS.find(q=>q.champ&&q.i===id-1);if(!o||(seulHauts&&!o.haut))break;
    const [gx,gy]=gradChamp(dObs,e.x,e.y);e.x+=gx*(r-d+0.02);e.y+=gy*(r-d+0.02);heurt=o;
  }
  for(const o of OBS){
    if(o.champ||(seulHauts&&!o.haut))continue;
    if(o.c){const dx=e.x-o.x,dy=e.y-o.y,d=hyp(dx,dy),m=o.r+r;if(d<m){heurt=o;if(d<1e-4){e.x+=m;continue;}e.x=o.x+dx/d*m;e.y=o.y+dy/d*m;}}
    else{
      const qx=clamp(e.x,o.x-o.w/2,o.x+o.w/2),qy=clamp(e.y,o.y-o.d/2,o.y+o.d/2),dx=e.x-qx,dy=e.y-qy,d=hyp(dx,dy);
      if(d<r){heurt=o;
        if(d>1e-4){e.x=qx+dx/d*r;e.y=qy+dy/d*r;}
        else{const l=e.x-(o.x-o.w/2),ri=(o.x+o.w/2)-e.x,t=e.y-(o.y-o.d/2),b=(o.y+o.d/2)-e.y,mn=Math.min(l,ri,t,b);
          if(mn===l)e.x=o.x-o.w/2-r;else if(mn===ri)e.x=o.x+o.w/2+r;else if(mn===t)e.y=o.y-o.d/2-r;else e.y=o.y+o.d/2+r;}
      }
    }
  }
  for(let k=0;k<3;k++){const d=dMur(e.x,e.y);if(d>=r)break;const [gx,gy]=gradChamp(dMur,e.x,e.y);e.x+=gx*(r-d+0.02);e.y+=gy*(r-d+0.02);heurt=heurt||'mur';}
  return heurt;
}
function obsEn(x,y,m,seulHauts){   /* (les trous du vert : une seule lecture du champ ; puis ce qui a été posé, comme la dalle plantée) */
  const k=kCase(x,y);if(k>=0&&CH_ID[k]&&CH_OBS[k]/100<m+0.05){const id=CH_ID[k]-1;for(const o of OBS)if(o.champ&&o.i===id&&(!seulHauts||o.haut))return o;}
  for(const o of OBS){if(o.champ||(seulHauts&&!o.haut))continue;if(dansObs(x,y,o,m))return o;}return null;}
/* le regard : arrêté par les obstacles et par les murs (les comptoirs, les blocs, les cages… qui avancent dans la salle) */
function bloqueVue(x,y,m,seulHauts){if(dMur(x,y)<=0.02)return true;for(const o of OBS){if(o.fond||(seulHauts&&!o.haut))continue;if(dansObs(x,y,o,m))return true;}return false;}
function vue(ax,ay,bx,by,seulHauts){
  const d=hyp(bx-ax,by-ay),n=Math.ceil(d/0.2);
  for(let k=1;k<n;k++){const t=k/n,x=lerp(ax,bx,t),y=lerp(ay,by,t);if(bloqueVue(x,y,0.04,seulHauts))return false;}
  return true;
}
function rayon(x,y,a,max,m,seulHauts){const c=Math.cos(a),s=Math.sin(a);for(let L=0.3;L<max;L+=0.15){const qx=x+c*L,qy=y+s*L;if(horsSalle(qx,qy,m))return L;for(const o of OBS){if(o.fond||(seulHauts&&!o.haut))continue;if(dansObs(qx,qy,o,m))return L;}}return max;}
function dansNuage(x,y){for(const n of nuages)if(hyp(x-n.x,y-n.y)<n.r)return true;return false;}
