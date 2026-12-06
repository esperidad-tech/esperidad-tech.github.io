/* ======================= ce qu'on voit (combat du Pisteur en 3D, 2 décembre) =======================
   La salle, le Pisteur et les golems sont dessinés en 3D par la page de l'essai (essai3d.js, mode « combat » : window.COMBAT) :
   elle lit l'état du jeu dans window.JEU. Ici, deux dessins à plat, avec le code du jeu 2D :
   - LE SOL (sx) : une grande image vue de haut (FT points par pas) où l'on dessine les zones rouges, les regards des golems, la piste,
     les anneaux ; la 3D la pose sur le sol peint (cachée par ce qui est devant) ;
   - PAR-DESSUS (cx, le canevas #jeu, transparent) : la vie, les bandages, les marques au-dessus des golems, les textes, le pouce. */
const can=$('jeu'),cx=can.getContext('2d');
let S=1,Ws=900,Hs=410,camX=0,camY=0,insetG=0,insetD=0;
const FIN=[1.5e6,0.95e6,0.6e6,0.42e6];let finesse=0,vitesseApp=0;
function mesurerAppareil(){const t0=performance.now();let n=0;while(performance.now()-t0<40){champ(17,10);n++;}vitesseApp=n;}
const sonde=document.createElement('div');sonde.style.cssText='position:fixed;left:0;top:0;width:1px;height:1px;visibility:hidden;padding-left:env(safe-area-inset-left);padding-right:env(safe-area-inset-right)';document.body.appendChild(sonde);
function taille(){
  const vw=innerWidth,vh=innerHeight;
  Hs=vw/vh*410<620?620*vh/vw:410;
  const dpr=Math.min(devicePixelRatio||1,2);can.width=Math.max(1,Math.round(vw*dpr));can.height=Math.max(1,Math.round(vh*dpr));S=can.height/Hs;Ws=can.width/S;
  const cs=getComputedStyle(sonde);insetG=(parseFloat(cs.paddingLeft)||0)*Hs/vh;insetD=(parseFloat(cs.paddingRight)||0)*Hs/vh;
  verifTourne();
}
function verifTourne(){const t=innerHeight>innerWidth*1.05;if(t!==tourne){tourne=t;$('tourne').classList.toggle('on',t);dernier=performance.now();}}
addEventListener('resize',taille);addEventListener('orientationchange',()=>setTimeout(taille,200));
/* ce que l'ancien jeu préparait (le décor, les images des golems) : ici, c'est la 3D qui charge (window.V3PRET) */
const Salle={pret:true,SB:1,adapter(){},preparer(s,ok){ok&&ok();},TORCHES:[],LAMPES:[],portes:[]};
const PS={get essentiel(){return !!window.V3PRET;},get avance(){return window.V3AVANCE||0;},complet:true,lancer(){},rythme(){},dessiner(){return true;}},S0=null;
const GS={regler(){},prevoir(){},precuire(){},file:null,image(){return null;},ombre(){return null;}};
function preparerImages(){}
/* un point du jeu (X, Y, hauteur) → l'écran, en points (Ws × Hs) ; null s'il est derrière la caméra */
function scr(X,Y,z){const V=window.V3;if(!V)return null;const e=V.ecran(X-DX,Y,z||0);if(!e)return null;return [e.x*Ws/innerWidth,e.y*Hs/innerHeight];}
function visible(X,Y,m){return X>-m&&X<Ws+m&&Y>-m&&Y<Hs+m;}
/* (Romain : « un golem que le joueur n'a pas sous les yeux ne voit pas le Pisteur ») : l'écran tel qu'il se pose autour du Pisteur immobile */
function margeEcran(x,y){const V=window.V3;if(!V||!V.surEcran)return -1;const e=V.surEcran(x-DX,y,P.x-DX,P.y),X=e[0]*Ws,Y=e[1]*Hs;return Math.min(X,Ws-X,Y-20,Hs+16-Y);}
function majCamera(){}
const ligne=(a,b,c,d)=>{cx.beginPath();cx.moveTo(a,b);cx.lineTo(c,d);cx.stroke();};
const disque=(x,y,r)=>{cx.beginPath();cx.arc(x,y,Math.max(0.1,r),0,TAU);cx.fill();};
const ovale=(x,y,rx,ry)=>{cx.beginPath();cx.ellipse(x,y,Math.max(0.1,rx),Math.max(0.1,ry),0,0,TAU);cx.fill();};
function polyE(pts,f,s){cx.beginPath();for(let i=0;i<pts.length;i++)i?cx.lineTo(pts[i][0],pts[i][1]):cx.moveTo(pts[i][0],pts[i][1]);cx.closePath();if(f){cx.fillStyle=f;cx.fill();}if(s){cx.strokeStyle=s;cx.stroke();}}
const RG='rgba(255,46,34,';

/* ======================= le sol : une image vue de haut, posée par la 3D sur le sol peint ======================= */
const FT=24,LW=FT/46*1.3,solC=document.createElement('canvas');solC.width=Math.round((MO.cnx*MO.cpas)*FT);solC.height=Math.round((MO.cny*MO.cpas)*FT);
const sx=solC.getContext('2d',{willReadFrequently:true});   /* (5 décembre au soir : ce dessin est renvoyé à la carte graphique à chaque image ; gardé en mémoire ordinaire, il n'a plus à en être relu d'abord — mesuré : 6 ms par image de moins sur l'ordinateur d'essai) */
const fx=X=>(X-CX0)*FT,fy=Y=>(Y-CY0)*FT;
const sdisque=(x,y,r)=>{sx.beginPath();sx.arc(x,y,Math.max(0.1,r),0,TAU);sx.fill();};
const sovale=(x,y,rx,ry)=>{sx.beginPath();sx.ellipse(x,y,Math.max(0.1,rx),Math.max(0.1,ry),0,0,TAU);sx.fill();};
const sligne=(a,b,c,d)=>{sx.beginPath();sx.moveTo(a,b);sx.lineTo(c,d);sx.stroke();};
function solPoly(pts){sx.beginPath();for(let i=0;i<pts.length;i++){const X=fx(pts[i][0]),Y=fy(pts[i][1]);i?sx.lineTo(X,Y):sx.moveTo(X,Y);}sx.closePath();}
function solRect(x,y,a,u0,u1,l){const c=Math.cos(a),s=Math.sin(a),h=l/2;return [[x+c*u0+s*h,y+s*u0-c*h],[x+c*u1+s*h,y+s*u1-c*h],[x+c*u1-s*h,y+s*u1+c*h],[x+c*u0-s*h,y+s*u0+c*h]];}
function solEll(x,y,r){sx.beginPath();sx.ellipse(fx(x),fy(y),Math.max(0.1,r*FT),Math.max(0.1,r*FT),0,0,TAU);}
/* une zone rouge : le contour (plus vif quand elle s'est figée), et dedans le remplissage qui dit quand le coup tombe */
function zoneRemplie(fondF,dedansF,fige){
  fondF();sx.fillStyle=RG+(fige?'.30)':'.2)');sx.fill();
  sx.strokeStyle=fige?((((tReel*14)|0)%2)?'rgba(255,226,190,.95)':RG+'1)'):RG+'.85)';sx.lineWidth=(fige?3.4:2.4)*LW;sx.stroke();
  dedansF();sx.fillStyle=RG+'.45)';sx.fill();
}
function dessinerZone(z){
  const p=clamp(z.p,0,1);sx.lineJoin='round';
  if(z.k==='cercle'){zoneRemplie(()=>solEll(z.x,z.y,z.r),()=>solEll(z.x,z.y,z.r*p),z.fige);}
  else if(z.k==='cone'){
    const secteur=R=>{const pts=[[z.x,z.y]];for(let i=0;i<=16;i++){const a=z.a-z.h+2*z.h*i/16;pts.push([z.x+Math.cos(a)*R,z.y+Math.sin(a)*R]);}solPoly(pts);};
    zoneRemplie(()=>secteur(z.R),()=>secteur(z.R*p),z.fige);
  }else if(z.k==='demi'){
    const n=z.lim?z.lim.length:25,secteur=k=>{const pts=[[z.x,z.y]];for(let i=0;i<n;i++){const a=z.a-Math.PI/2+Math.PI*i/(n-1),R=(z.lim?z.lim[i]:z.R)*k;pts.push([z.x+Math.cos(a)*R,z.y+Math.sin(a)*R]);}solPoly(pts);};
    zoneRemplie(()=>secteur(1),()=>secteur(p),z.fige);
  }else if(z.k==='anneau'){
    const X=fx(z.x),Y=fy(z.y),ann=(a,b)=>{sx.beginPath();sx.ellipse(X,Y,b*FT,b*FT,0,0,TAU);sx.moveTo(X+a*FT,Y);sx.ellipse(X,Y,a*FT,a*FT,0,0,TAU,true);};
    zoneRemplie(()=>ann(z.r0,z.r1),()=>ann(z.r0,z.r0+(z.r1-z.r0)*p),z.fige);
  }else if(z.k==='croix'){
    const bras=L=>{sx.beginPath();for(const q of [0,Math.PI/2]){const r=solRect(z.x,z.y,z.a+q,-L,L,z.l);sx.moveTo(fx(r[0][0]),fy(r[0][1]));for(let i=1;i<4;i++)sx.lineTo(fx(r[i][0]),fy(r[i][1]));sx.closePath();}};
    zoneRemplie(()=>bras(z.L),()=>bras(Math.max(0.3,z.L*p)),z.fige);
  }else if(z.k==='fin'){
    const ex=z.x+Math.cos(z.a)*z.L,ey=z.y+Math.sin(z.a)*z.L;
    sx.strokeStyle=z.fige?((((tReel*22)|0)%2)?'rgba(255,236,200,.95)':RG+'1)'):RG+(0.5+p*0.45)+')';sx.lineWidth=(z.fige?4.4:2.6)*LW;
    if(!z.fige)sx.setLineDash([9*LW,7*LW]);sligne(fx(z.x),fy(z.y),fx(ex),fy(ey));sx.setLineDash([]);
    sx.fillStyle=RG+'.9)';sdisque(fx(ex),fy(ey),(z.fige?6:4.5)*LW);
  }else{
    const L0=0.25;zoneRemplie(()=>solPoly(solRect(z.x,z.y,z.a,L0,z.L,z.l)),()=>solPoly(solRect(z.x,z.y,z.a,L0,L0+(z.L-L0)*p,z.l)),z.fige);
    if(z.k==='fleche'){const c=Math.cos(z.a),s=Math.sin(z.a),tx=z.x+c*(z.L+0.45),ty=z.y+s*(z.L+0.45),bx=z.x+c*z.L,by=z.y+s*z.L,h=z.l*0.85;
      solPoly([[tx,ty],[bx+s*h,by-c*h],[bx-s*h,by+c*h]]);sx.fillStyle=RG+(0.5+p*0.5)+')';sx.fill();}
    if(z.k==='ligne'){sx.strokeStyle=RG+'.7)';sx.lineWidth=(2.6)*LW;const c=Math.cos(z.a),s=Math.sin(z.a);
      for(let u=1.2;u<z.L-0.3;u+=1.3){const ux=z.x+c*u,uy=z.y+s*u,h=z.l*0.3;sx.beginPath();sx.moveTo(fx(ux-c*0.35+s*h),fy(uy-s*0.35-c*h));sx.lineTo(fx(ux),fy(uy));sx.lineTo(fx(ux-c*0.35-s*h),fy(uy-s*0.35+c*h));sx.stroke();}}
  }
}
/* le long regard d'un golem à découvert : le sol un peu éclairci, coupé par les murs */
function porteeRegard(x,y,a,max){const c=Math.cos(a),s=Math.sin(a);for(let L=0.15;L<max;L+=0.15){if(bloqueVue(x+c*L,y+s*L,0.04,false))return Math.max(0,L-0.15);}return max;}
function dessinerRegard(g,f){
  const m=margeEcran(g.x,g.y);if(m<=0)return;
  const k=f*Math.min(1,m/REG.vue.marge),c=g.T.cone,R=REG.vue.portee,n=18;
  sx.save();sx.translate(fx(g.x),fy(g.y));sx.beginPath();sx.moveTo(0,0);
  for(let i=0;i<=n;i++){const a=g.reg-c+2*c*i/n,L=porteeRegard(g.x,g.y,a,R)*FT;sx.lineTo(Math.cos(a)*L,Math.sin(a)*L);}
  sx.closePath();
  const col=g.voit?'255,176,140':'255,240,208',al=(g.voit?0.3:0.2)*k;
  const gr=sx.createRadialGradient(0,0,g.r*FT,0,0,R*FT);gr.addColorStop(0,`rgba(${col},${al})`);gr.addColorStop(0.6,`rgba(${col},${al*0.55})`);gr.addColorStop(1,`rgba(${col},0)`);sx.fillStyle=gr;
  sx.fill();sx.restore();
}
function eventail(g){
  const pts=[[g.x,g.y]],c=REG.ombre.cone,R=REG.ombre.portee;
  for(let i=0;i<=8;i++){const a=g.reg-c+2*c*i/8,L=Math.min(R,rayon(g.x,g.y,a,R,0.04));pts.push([g.x+Math.cos(a)*L,g.y+Math.sin(a)*L]);}
  return pts;
}
function dessinerSol(){
  sx.setTransform(1,0,0,1,0,0);sx.clearRect(0,0,solC.width,solC.height);
  for(const q of parts)if(q.k==='tas'){const a=Math.min(1,q.vie/0.6),X=fx(q.x),Y=fy(q.y),s=q.s*FT/46;sx.globalAlpha=a;sx.fillStyle='#262931';
    for(let i=0;i<6;i++)sovale(X+Math.cos(i*2.1)*9*s,Y+Math.sin(i*2.1)*5*s,5*s,4*s);sx.fillStyle='rgba(255,110,40,.7)';sdisque(X,Y,2.5*s);sx.globalAlpha=1;}
  if(nFlair>0&&phase==='vague'){
    let i0=1e9;for(const g of G)if(g.type==='chien'&&g.colere&&vivant(g)&&g.pi<i0)i0=g.pi;
    i0=Math.max(i0-pisteBase,piste.length-170,0);
    sx.fillStyle=P.fondu>0.5?'rgba(214,190,255,.65)':'rgba(255,196,120,.6)';
    for(let i=i0;i<piste.length;i++){const c=piste[i];sovale(fx(c.x)+(i%2?2:-2)*LW,fy(c.y),2.4*LW,2*LW);}
  }
  if(P.fondu<0.95&&phase==='vague'&&P.etat!=='aterre'){
    for(const g of G){if(vivant(g)&&g.sonne<=0&&!g.dort&&!g.penche&&g.vuMaint&&g.etat!=='roule'&&g.etat!=='ramasse'&&!g.enrage)dessinerRegard(g,1-P.fondu);}
  }
  if(P.fondu>0.05&&phase==='vague'){
    const f=P.fondu;
    for(const g of G){
      if(!vivant(g)||g.sonne>0||g.dort||g.penche||!g.vuMaint||g.etat==='roule'||g.etat==='ramasse'||g.enrage)continue;
      solPoly(eventail(g));
      if(P.capeT>0){sx.fillStyle=`rgba(255,224,138,${0.1*f})`;sx.fill();sx.strokeStyle=`rgba(255,224,138,${0.35*f})`;sx.lineWidth=(1.5)*LW;sx.setLineDash([4*LW,5*LW]);sx.stroke();sx.setLineDash([]);continue;}
      if(g.hes>0.02){sx.fillStyle=`rgba(255,150,40,${(0.25+g.hes*0.4)*f})`;sx.fill();sx.strokeStyle=`rgba(255,180,70,${(0.65+g.hes*0.35)*f})`;sx.lineWidth=(2.4)*LW;}
      else{sx.fillStyle=`rgba(255,244,214,${0.2*f})`;sx.fill();sx.strokeStyle=`rgba(255,244,214,${0.6*f})`;sx.lineWidth=(1.6)*LW;}
      sx.stroke();
    }
    const g=P.aPortee,h=P.cibleSO;
    if(g&&vivant(g)){sx.strokeStyle=`rgba(200,170,255,${0.75+0.25*Math.sin(tReel*9)})`;sx.lineWidth=(3)*LW;solEll(g.x,g.y,g.r+0.32);sx.stroke();}
    if(h&&vivant(h)){sx.strokeStyle='rgba(200,170,255,.75)';sx.lineWidth=(2.4)*LW;sx.setLineDash([6*LW,5*LW]);solEll(h.x,h.y,h.r+0.32);sx.stroke();sx.setLineDash([]);}
  }
  for(const c of [P.cibles.fleche,P.cibles.sifflet]){if(!c||!vivant(c))continue;sx.strokeStyle='rgba(255,224,138,.6)';sx.lineWidth=(2)*LW;sx.setLineDash([3*LW,5*LW]);solEll(c.x,c.y,c.r+0.46);sx.stroke();sx.setLineDash([]);}
  for(const L of leurres){if(tReel>=L.t)continue;const p=(tReel*0.8)%1;sx.strokeStyle=`rgba(255,224,138,${0.85*(1-p)})`;sx.lineWidth=(2.4)*LW;solEll(L.x,L.y,0.35+p*1.1);sx.stroke();}
  for(const o of obus){const k=clamp(o.t/o.dur,0,1);zoneRemplie(()=>solEll(o.x1,o.y1,o.r),()=>solEll(o.x1,o.y1,o.r*k),true);}
  for(const g of G)if(g.zone)dessinerZone(g.zone);
  for(const g of G){if(g.balai&&tReel-g.balai.t<0.22&&vivant(g)){const a=1-(tReel-g.balai.t)/0.22,R=REG.faucheur.rayon,pts=[[g.x,g.y]];for(let i=0;i<=12;i++){const t=g.balai.a-Math.PI/2+Math.PI*i/12;pts.push([g.x+Math.cos(t)*R,g.y+Math.sin(t)*R]);}solPoly(pts);sx.fillStyle=`rgba(255,220,180,${0.55*a})`;sx.fill();}}
  for(const q of parts){
    if(q.k==='onde'){const a=clamp(q.vie/q.max,0,1);sx.strokeStyle=`rgba(255,240,210,${a})`;sx.lineWidth=(3)*LW;solEll(q.x,q.y,(1-a)*0.9*q.s+0.13);sx.stroke();}
    else if(q.k==='souffle'){const a=clamp(q.vie/q.max,0,1),n=q.lim.length,pts=[[q.x,q.y]];for(let i=0;i<n;i++){const t=q.a-Math.PI/2+Math.PI*i/(n-1);pts.push([q.x+Math.cos(t)*q.lim[i],q.y+Math.sin(t)*q.lim[i]]);}
      solPoly(pts);sx.fillStyle=`rgba(255,140,60,${0.6*a})`;sx.fill();sx.strokeStyle=`rgba(255,236,190,${a})`;sx.lineWidth=(3)*LW;sx.stroke();}
    else if(q.k==='cri'){const a=clamp(q.vie/q.max,0,1),R=(1-a)*REG.cri;sx.strokeStyle=`rgba(255,210,58,${a*0.85})`;sx.lineWidth=(2.6)*LW;for(const k of [1,0.72])if(R*k>0.3){solEll(q.x,q.y,R*k);sx.stroke();}}
  }
  /* le Pisteur : la cape d'ombre, le bandage (des anneaux qui se referment), la flèche de sa direction, le ralenti */
  const X=fx(P.x),Y=fy(P.y),cs=Math.cos(P.fa),sn=Math.sin(P.fa);
  if(P.capeT>0&&P.etat!=='aterre'){const k=clamp(P.capeT/REG.cartes.cape.dur,0,1);sx.strokeStyle='rgba(50,34,8,.75)';sx.lineWidth=(6)*LW;solEll(P.x,P.y,0.78);sx.stroke();
    sx.strokeStyle='#ffe08a';sx.lineWidth=(3.6)*LW;sx.beginPath();sx.arc(X,Y,0.78*FT,-Math.PI/2,-Math.PI/2+TAU*k);sx.stroke();}
  if(P.etat==='bandage'){const k=clamp(P.t/REG.bandage.dur,0,1);sx.strokeStyle='rgba(16,40,30,.75)';sx.lineWidth=(5.5)*LW;solEll(P.x,P.y,0.6);sx.stroke();
    sx.strokeStyle='#9fe6c0';sx.lineWidth=(3.4)*LW;sx.beginPath();sx.arc(X,Y,0.6*FT,-Math.PI/2,-Math.PI/2+TAU*k);sx.stroke();}
  if(!BLOQUE[P.etat]&&P.etat!=='sautOmbre'&&P.etat!=='bandage'&&etatJeu==='jeu'){
    const c=P.ombre?'200,170,255':'91,224,230';sx.fillStyle=`rgba(${c},.65)`;
    solPoly([[P.x+cs*1.02,P.y+sn*1.02],[P.x+cs*0.72-sn*0.2,P.y+sn*0.72+cs*0.2],[P.x+cs*0.72+sn*0.2,P.y+sn*0.72-cs*0.2]]);sx.fill();
  }
  if(P.lentT>0){sx.strokeStyle='rgba(255,176,112,.9)';sx.lineWidth=(2.8)*LW;sx.setLineDash([4*LW,4*LW]);solEll(P.x,P.y,0.5);sx.stroke();sx.setLineDash([]);}
  /* le réparateur penché : l'anneau qui se referme sur le blessé */
  for(const g of G){const o=g.soin;if(!g.penche||!o||!vivant(g)||!vivant(o))continue;const k=clamp(g.soinT/REG.repare.T,0,1);
    sx.strokeStyle='rgba(10,40,24,.7)';sx.lineWidth=(5.5)*LW;solEll(o.x,o.y,o.r+0.3);sx.stroke();sx.strokeStyle='#7dffaf';sx.lineWidth=(3.4)*LW;sx.beginPath();sx.arc(fx(o.x),fy(o.y),(o.r+0.3)*FT,-Math.PI/2,-Math.PI/2+TAU*k);sx.stroke();}
  window.SOLMAJ=(window.SOLMAJ||0)+1;
}

/* ======================= par-dessus : ce qui flotte au-dessus des têtes ======================= */
function etoiles(X,Y,n,r){for(let i=0;i<n;i++){const a=tReel*4+i*TAU/n,x=X+Math.cos(a)*r,y=Y+Math.sin(a)*r*0.32;polyE([[x,y-4.5],[x+1.4,y-1.4],[x+4.5,y],[x+1.4,y+1.4],[x,y+4.5],[x-1.4,y+1.4],[x-4.5,y],[x-1.4,y-1.4]],'#ffd23a','#7a5a08');}}
function teteDeMort(X,Y,s){
  cx.fillStyle='rgba(30,10,60,.85)';disque(X,Y,9.5*s);
  cx.fillStyle='#fff';cx.beginPath();cx.arc(X,Y-1.5*s,6.4*s,0,TAU);cx.fill();cx.fillRect(X-3.6*s,Y+2*s,7.2*s,4.6*s);
  cx.fillStyle='#2a1460';disque(X-2.5*s,Y-1.8*s,1.9*s);disque(X+2.5*s,Y-1.8*s,1.9*s);polyE([[X,Y+0.6*s],[X-1.2*s,Y+2.6*s],[X+1.2*s,Y+2.6*s]],'#2a1460');
  cx.fillRect(X-1.9*s,Y+4.2*s,0.9*s,2.4*s);cx.fillRect(X+1*s,Y+4.2*s,0.9*s,2.4*s);
}
function marquesGolem(g){
  if(g.etat==='mort')return;
  /* le brouillard léger : derrière un pilier ou un grand mur, on ne voit plus qu'une silhouette pâle, là où on l'a vu en dernier */
  const d=hyp(g.x-P.x,g.y-P.y),vu=g.etat==='entre'||d<2.6||vue(P.x,P.y,g.x,g.y,true);
  g.vuMaint=vu;if(vu){g.vx=g.x;g.vy=g.y;g.jamaisVu=false;}else if(g.jamaisVu)return;
  if(g.fantome)return;
  const H=(g.H3||g.T.h*1.4)+(vu?g.z:0),e=scr(vu?g.x:g.vx,vu?g.y:g.vy,H);if(!e)return;
  const X=e[0];let yh=e[1]-8;
  if(!vu){cx.fillStyle='rgba(200,210,255,.75)';cx.font='900 13px Nunito,sans-serif';cx.textAlign='center';cx.fillText('?',X,yh);return;}
  if(g.sonne>0){etoiles(X,yh,3,13);yh-=12;}
  if(g.dort){cx.textAlign='center';cx.textBaseline='middle';
    for(let i=0;i<3;i++){const u=((tReel*0.55+i/3)%1),s=9+u*9;cx.globalAlpha=(1-u)*0.95;cx.font='900 '+s+'px Nunito,sans-serif';cx.lineWidth=3;cx.strokeStyle='rgba(30,20,0,.8)';cx.strokeText('z',X+8+u*16,yh-u*30);cx.fillStyle='#ffe08a';cx.fillText('z',X+8+u*16,yh-u*30);}
    cx.globalAlpha=1;}
  if(g.hp<g.max||P.fondu>0.5||g.type==='colosse'){
    const w=g.type==='colosse'?84:g.max>=80?46:34,k=Math.max(0,g.hp/g.max);
    cx.fillStyle='rgba(0,0,0,.7)';cx.fillRect(X-w/2-1,yh-6,w+2,6);
    cx.fillStyle=g.T.armure?'#b9c8d8':g.hp<=REG.embuscade.dmg?'#c8a6ff':'#e0473a';cx.fillRect(X-w/2,yh-5,w*k,4);
    if(g.max>REG.embuscade.dmg){cx.fillStyle='rgba(255,255,255,.8)';cx.fillRect(X-w/2+w*REG.embuscade.dmg/g.max-0.5,yh-6,1,6);}
    yh-=10;
  }
  const couvert=gardeDe(g);
  if(couvert){const s=1+0.06*Math.sin(tReel*7),y0=yh-10;polyE([[X-7*s,y0-8*s],[X+7*s,y0-8*s],[X+7*s,y0],[X,y0+8*s],[X-7*s,y0]],'#cfd8e6','#2a3140');cx.fillStyle='#5a6674';cx.fillRect(X-1,y0-6*s,2,10*s);yh-=22;}
  else if(P.ombre&&g.hp<=REG.embuscade.dmg){teteDeMort(X,yh-9,1+0.08*Math.sin(tReel*8));yh-=22;}
  if((g.colere||g.furie||g.boule||g.enrage||g.dechaine)&&!g.dort){
    const r=6+1.2*Math.sin(tReel*9+g.id*6),pts=[];for(let i=0;i<10;i++){const a=i*TAU/10-Math.PI/2,q=i%2?r*0.42:r;pts.push([X+Math.cos(a)*q,yh-8+Math.sin(a)*q]);}
    cx.lineWidth=1.4;polyE(pts,'#ff3a2a','#3a0806');yh-=17;
  }
  {const mf=P.cibles.fleche===g,ms=P.cibles.sifflet===g;
    if(mf||ms){let x0=X-(mf&&ms?10:0);const y0=yh-12,p=1+0.07*Math.sin(tReel*6);
      for(const k of [mf?'f':'',ms?'s':'']){if(!k)continue;
        cx.fillStyle='rgba(30,22,6,.9)';disque(x0,y0,8.5*p);cx.strokeStyle='#ffd23a';cx.lineWidth=1.6;cx.beginPath();cx.arc(x0,y0,8.5*p,0,TAU);cx.stroke();
        if(k==='f'){cx.strokeStyle='#ffe08a';cx.lineWidth=1.8;cx.lineCap='round';ligne(x0-4,y0+4,x0+4,y0-4);ligne(x0+4,y0-4,x0+0.3,y0-3.6);ligne(x0+4,y0-4,x0+3.6,y0-0.3);}
        else{cx.fillStyle='#ffe08a';cx.font='900 12px Nunito,sans-serif';cx.textAlign='center';cx.textBaseline='middle';cx.fillText('♪',x0,y0+0.5);}
        x0+=20;}
      yh-=24;}}
  if(g.dort)return;
  if(g.leurre&&tReel<g.leurre.t){cx.font='900 17px Nunito,sans-serif';cx.textAlign='center';cx.textBaseline='alphabetic';cx.lineWidth=3.5;cx.strokeStyle='#210';cx.strokeText('♪ ?',X,yh);cx.fillStyle='#ffe08a';cx.fillText('♪ ?',X,yh);return;}
  if(tReel<g.excl){const k=1-(g.excl-tReel)/0.8;cx.font='900 '+(22+8*Math.sin(Math.min(1,k*4)*Math.PI))+'px Nunito,sans-serif';cx.textAlign='center';cx.textBaseline='alphabetic';cx.lineWidth=4;cx.strokeStyle='#200';cx.strokeText('!',X,yh);cx.fillStyle='#ff4a3a';cx.fillText('!',X,yh);}
  else if(g.mode==='fouille'||(g.mode==='chasse'&&!g.voit&&g.reagit<=0)){cx.font='900 18px Nunito,sans-serif';cx.textAlign='center';cx.textBaseline='alphabetic';cx.lineWidth=3.5;cx.strokeStyle='#210';cx.strokeText('?',X,yh);cx.fillStyle='#ffd23a';cx.fillText('?',X,yh);}
}
function marquesPisteur(){
  const e=scr(P.x,P.y,2.0+P.z);if(!e)return;const [X,Y]=e;
  if(P.etat==='sonne'||P.etat==='plaque')etoiles(X,P.etat==='plaque'?Y+40:Y,3,13);
  if(P.saigne.length){cx.fillStyle='#ff3a2a';for(let i=0;i<Math.min(6,P.saigne.length);i++){const x=X-((Math.min(6,P.saigne.length)-1)*4)+i*8,y=Y-6;cx.beginPath();cx.moveTo(x,y-5);cx.quadraticCurveTo(x+4.5,y+2,x,y+4);cx.quadraticCurveTo(x-4.5,y+2,x,y-5);cx.fill();}}
}
function dessinerAir(){
  cx.lineCap='round';
  for(const g of G){const o=g.soin;if(!g.penche||!o||!vivant(g)||!vivant(o))continue;
    const a=scr(g.x,g.y,0.9),b=scr(o.x,o.y,(o.H3||o.T.h)*0.5);if(!a||!b)continue;const n=6;
    cx.strokeStyle='rgba(120,255,170,.85)';cx.lineWidth=2;cx.beginPath();cx.moveTo(a[0],a[1]);
    for(let i=1;i<n;i++){const u=i/n,w=Math.sin(tReel*22+i*1.9+g.id*9)*5;cx.lineTo(lerp(a[0],b[0],u)+w*0.5,lerp(a[1],b[1],u)+w);}
    cx.lineTo(b[0],b[1]);cx.stroke();}
  for(const g of G){if(g.etat!=='chaine'||!vivant(g))continue;
    const C=REG.colosse,k=g.accroche?1:clamp(g.t/C.chaineT[0],0,1),a=scr(g.x,g.y,2.2),p=scr(P.x,P.y,1.0);if(!a||!p)continue;const bx=lerp(a[0],p[0],k),by=lerp(a[1],p[1],k);
    cx.strokeStyle='#14100c';cx.lineWidth=6;ligne(a[0],a[1],bx,by);cx.strokeStyle='#b9a27a';cx.lineWidth=3;cx.setLineDash([7,5]);ligne(a[0],a[1],bx,by);cx.setLineDash([]);cx.fillStyle='#e8d9b0';disque(bx,by,4.5);}
}
function dessinerParts(){
  for(const q of parts){
    const a=clamp(q.vie/q.max,0,1);
    if(q.k==='e'||q.k==='cr'||q.k==='p'||q.k==='o'||q.k==='c'||q.k==='trait'){
      const e=scr(q.x,q.y,q.z||0);if(!e)continue;const X=e[0]+(q.ox||0),Y=e[1]+(q.oy||0);
      if(q.k==='e'){cx.globalAlpha=a;cx.fillStyle=q.c;cx.fillRect(X-1.6,Y-1.6,3.2,3.2);cx.globalAlpha=1;}
      else if(q.k==='cr'){cx.globalAlpha=a;polyE([[X,Y-q.s],[X+q.s*0.6,Y],[X,Y+q.s],[X-q.s*0.6,Y]],'#ff7a4a');cx.globalAlpha=1;}
      else if(q.k==='p'){cx.fillStyle=`rgba(150,150,160,${a*0.35})`;disque(X,Y,q.s*(1.4-a*0.4));}
      else if(q.k==='o'){cx.fillStyle=`rgba(150,110,230,${a*0.5})`;disque(X,Y,q.s*(1.5-a*0.5));}
      else if(q.k==='c'){cx.globalAlpha=Math.min(1,a*2);cx.save();cx.translate(X,Y);cx.rotate(q.r||0);cx.fillStyle=q.c||'#8a7a66';cx.fillRect(-q.s/2,-q.s/2,q.s,q.s*0.8);cx.restore();cx.globalAlpha=1;}
      else{const b=scr(q.x1,q.y1,0.8);if(!b)continue;const u=1-a,k0=Math.max(0,u*1.6-0.6),k1=Math.min(1,u*1.6);
        cx.strokeStyle='rgba(60,40,0,.8)';cx.lineWidth=4.5;ligne(lerp(e[0],b[0],k0),lerp(e[1],b[1],k0),lerp(e[0],b[0],k1),lerp(e[1],b[1],k1));
        cx.strokeStyle='#ffe08a';cx.lineWidth=2.4;ligne(lerp(e[0],b[0],k0),lerp(e[1],b[1],k0),lerp(e[0],b[0],k1),lerp(e[1],b[1],k1));}
      continue;
    }
    if(q.k==='t'){const e=scr(q.x,q.y,(q.z||0)+0.4);if(!e)continue;const X=e[0]+(q.ox||0),Y=e[1]+(q.oy||0);
      cx.globalAlpha=Math.min(1,a*2);cx.font='900 15px Nunito,sans-serif';cx.textAlign='center';cx.textBaseline='middle';cx.lineWidth=4;cx.strokeStyle='rgba(0,0,0,.78)';cx.strokeText(q.t,X,Y);cx.fillStyle=q.c;cx.fillText(q.t,X,Y);cx.globalAlpha=1;}
    else if(q.k==='note'){const e=scr(q.x,q.y,q.z||0);if(!e)continue;cx.globalAlpha=Math.min(1,a*2);cx.fillStyle='#ffe08a';cx.font='900 26px Nunito,sans-serif';cx.textAlign='center';cx.textBaseline='middle';cx.fillText('♪',e[0]+Math.sin(tReel*6)*6,e[1]-(1-a)*46);cx.globalAlpha=1;}
  }
}

/* ======================= l'interface dessinée (comme le jeu 2D) ======================= */
let joyVu=false,bandes=null;
const joyR=()=>Hs*0.13;
function dessinerInterface(){
  const L=14+insetG;
  if(!bandes){bandes={};for(const [n,c] of [['v','150,110,255'],['n','0,0,0']]){const b=document.createElement('canvas');b.width=4;b.height=48;const g=b.getContext('2d'),r=g.createLinearGradient(0,0,0,48);r.addColorStop(0,`rgba(${c},${n==='v'?0.55:0.6})`);r.addColorStop(1,`rgba(${c},0)`);g.fillStyle=r;g.fillRect(0,0,4,48);bandes[n]=b;}}
  cx.drawImage(bandes.n,0,0,Ws,54);
  if(P.fondu>0&&etatJeu==='jeu'){cx.globalAlpha=P.fondu;cx.drawImage(bandes.v,0,0,Ws,34);cx.save();cx.translate(0,Hs);cx.scale(1,-1);cx.drawImage(bandes.v,0,0,Ws,34);cx.restore();cx.globalAlpha=1;}
  { const w=190,h=13,x=L,y=11,k=clamp(P.hp/P.max,0,1);
    cx.fillStyle='rgba(0,0,0,.6)';cx.fillRect(x-2,y-2,w+4,h+4);
    cx.fillStyle='#3a1210';cx.fillRect(x,y,w,h);
    cx.fillStyle=k>0.5?'#58c46a':k>0.25?'#f0b030':'#e0473a';cx.fillRect(x,y,w*k,h);
    cx.fillStyle='rgba(255,255,255,.22)';cx.fillRect(x,y,w*k,3);
    cx.strokeStyle='rgba(243,212,138,.7)';cx.lineWidth=1.2;cx.strokeRect(x-1.5,y-1.5,w+3,h+3);
    cx.font='900 11px Nunito,sans-serif';cx.textAlign='center';cx.textBaseline='middle';cx.lineWidth=3;cx.strokeStyle='rgba(0,0,0,.7)';cx.strokeText(Math.ceil(P.hp)+' / '+P.max,x+w/2,y+h/2+0.5);cx.fillStyle='#fff';cx.fillText(Math.ceil(P.hp)+' / '+P.max,x+w/2,y+h/2+0.5);
    const nbB=REG.bandage.nb;
    for(let i=0;i<nbB;i++){
      const bx=x+w+12+i*15,plein=i<P.bandages;
      cx.fillStyle=plein?'#f1e7d0':'rgba(241,231,208,.13)';cx.fillRect(bx,y,11,h);
      if(plein){cx.fillStyle='#d8473a';cx.fillRect(bx+4.5,y+2.5,2,h-5);cx.fillRect(bx+2.5,y+h/2-1,6,2);}
      else{cx.strokeStyle='rgba(241,231,208,.3)';cx.lineWidth=1;cx.strokeRect(bx+0.5,y+0.5,10,h-1);}
    }
    for(let i=0;i<P.saigne.length&&i<6;i++){const gx=x+w+22+nbB*15+i*11,gy=y+h/2+1.5;cx.fillStyle='#ff4a3a';disque(gx,gy,3.6);polyE([[gx-3.1,gy-1.6],[gx,gy-8],[gx+3.1,gy-1.6]],'#ff4a3a',null);}
  }
  cx.font='800 12px Nunito,sans-serif';cx.textAlign='left';cx.textBaseline='top';
  if(etatJeu==='jeu'&&!demo&&!essai){
    cx.fillStyle='rgba(241,231,208,.85)';cx.fillText(`Vague ${vague+1} / ${VAGUES.length}`,L,32);
    if(phase==='vague'){cx.font='900 15px Nunito,sans-serif';cx.fillStyle=P.ombre?'#c8b6ff':nVoient>0?'#ff7a6a':'#9fe6c0';cx.fillText(P.ombre?'◐':nVoient>0?'◉':'○',L+88,30);}
  }
  cx.textAlign='center';cx.textBaseline='middle';
  if(bandeau&&tReel-bandeau.t<2.8){const t=tReel-bandeau.t,a=t<0.3?t/0.3:t>2.2?Math.max(0,(2.8-t)/0.6):1;cx.globalAlpha=a;
    cx.fillStyle='rgba(4,7,14,.6)';cx.fillRect(Ws/2-130,Hs*0.36-24,260,48);cx.fillStyle='#f3d48a';cx.font='700 24px Cinzel,Georgia,serif';cx.fillText(bandeau.a,Ws/2,Hs*0.36);cx.globalAlpha=1;}
  for(const g of G){
    if(!vivant(g)||!g.vuMaint)continue;
    const e=scr(g.x,g.y,1);if(!e)continue;const [sx_,sy_]=e;
    if(sx_>-6&&sx_<Ws+6&&sy_>-6&&sy_<Hs+6)continue;
    const dx=sx_-Ws/2,dy=sy_-Hs/2,m=26,k=Math.min((Ws/2-m-insetD)/Math.abs(dx||1e-3),(Hs/2-m)/Math.abs(dy||1e-3)),ex=Ws/2+dx*k,ey=Hs/2+dy*k,a=Math.atan2(dy,dx);
    const dang=!!g.zone,s=dang?13+3*Math.sin(tReel*14):9;
    cx.save();cx.translate(ex,ey);cx.rotate(a);polyE([[s,0],[-s*0.7,-s*0.75],[-s*0.4,0],[-s*0.7,s*0.75]],dang?'#ff4a3a':g.voit?'rgba(224,71,58,.9)':'rgba(255,244,214,.75)','rgba(0,0,0,.5)');cx.restore();
  }
  const R=joyR();
  if(joy.id!==null){cx.fillStyle='rgba(10,16,30,.35)';disque(joy.bx,joy.by,R);cx.strokeStyle='rgba(243,212,138,.55)';cx.lineWidth=2;cx.beginPath();cx.arc(joy.bx,joy.by,R,0,TAU);cx.stroke();
    cx.fillStyle='rgba(243,212,138,.6)';disque(joy.bx+joy.vx*R,joy.by+joy.vy*R,R*0.42);}
  else if(etatJeu==='jeu'){const x=L+R+16,y=Hs-R-22;cx.strokeStyle='rgba(243,212,138,.22)';cx.lineWidth=2;cx.beginPath();cx.arc(x,y,R,0,TAU);cx.stroke();cx.fillStyle='rgba(243,212,138,.18)';disque(x,y,R*0.42);
    if(!joyVu){const p=(tReel%1);cx.strokeStyle=`rgba(255,210,58,${0.95*(1-p)})`;cx.lineWidth=3;cx.beginPath();cx.arc(x,y,R*0.42+p*18,0,TAU);cx.stroke();}}
}
function dessiner(dt){
  cx.setTransform(1,0,0,1,0,0);cx.clearRect(0,0,can.width,can.height);
  if(!window.V3PRET)return;
  dessinerSol();
  cx.setTransform(S,0,0,S,0,0);
  for(const g of G)marquesGolem(g);
  if(etatJeu==='jeu')marquesPisteur();
  dessinerAir();dessinerParts();
  if(flashR>0){cx.globalAlpha=flashR*0.5;cx.fillStyle='#a01010';cx.fillRect(0,0,Ws,Hs);cx.globalAlpha=1;}
  if(flashB>0){cx.globalAlpha=flashB*0.6;cx.fillStyle='#fff6e0';cx.fillRect(0,0,Ws,Hs);cx.globalAlpha=1;}
  if(flashV>0){cx.globalAlpha=flashV*0.35;cx.fillStyle='#7a4fd6';cx.fillRect(0,0,Ws,Hs);cx.globalAlpha=1;}
  dessinerInterface();
}
/* ======================= le pont vers la 3D ======================= */
window.JEU={P,secousse:a=>secousse(a),get G(){return G;},get javs(){return javs;},get obus(){return obus;},get OBS(){return OBS;},get parts(){return parts;},REG,DX,MO,solC,
  get etat(){return etatJeu;},get pause(){return enPause;},get sec(){return sec;},get hitstop(){return hitstop;},get t(){return tReel;},get porte(){return porte;},get alerte(){return alerte;},
  get phase(){return phase;},get vague(){return vague;},vivant:g=>vivant(g),porteeRegard,solZ:null};
