/* ======================= LA PHASE 2 DU PISTEUR (enquête 10) : DANS LE TEMPLE, DANS LE DOS DE GROSBEC =======================
   Romain, 6 décembre, 14 h 12-14 h 17 : « une grande salle qui n'est pas la même que la phase 1 ; au milieu, Raban dans le cristal et
   Elyra qui le soigne pour qu'il tienne le coup ; en haut, Grosbec de dos, avec une aura de feu : le Pisteur ne peut pas aller le taper ;
   une console où l'on tape le code ; à chaque erreur, une nouvelle vague : il ne faut pas faire d'erreur ; les vagues d'ennemis
   arrivent au fur et à mesure, de plus en plus compliquées. »
   Le reste vient de la Bible (§ 18.4 et § 18.14, point 11) : une escouade toutes les 30 s, quatre au plus ; la console ; 200 points à la
   dague une fois le code tapé (l'aura tombe, Grosbec est étourdi, plus d'escouade nouvelle) ; puis son code à lui, que les trois de
   devant tapent ; trois tiers (les orbes au 2e, cuirassés, un colosse et la danse des anneaux au 3e) ; la mort (10 s, il garde ce qu'il
   a fait, il revient dans l'ombre, dans un coin où les golems ne vont pas) ; les bandages illimités ; la vague de flammes (les trois de
   devant le préviennent ; il se cache derrière les murs ; les golems ne craignent pas le feu).
   RELIÉE AUX TROIS AUTRES (Romain, 8 déc., 9 h 55 : « il faut que la phase 2 du Pisteur soit reliée avec la phase 2 des autres ; il faut
   exactement le même timer pour les flammes ») : la partition commune (essai-3d/src/partition.js) dit, à la seconde près depuis le GO,
   quand la nappe de feu arrive (la vague de lave de ceux de devant) et quand les anneaux dansent ; elle donne aussi les codes : la console
   attend les symboles de ceux de devant, et son code à lui est celui qu'ils attendent. « Dès qu'il a détruit Grosbec, tout s'arrête » :
   son code s'affiche, on attend que tout le monde l'ait tapé, puis tout le monde touche GO en même temps (« 3, 2, 1… GO ! ») : tout le
   monde repart synchronisé.
   À QUATRE (le départ le propose) : personne ne crie à sa place ; on lui dit les symboles à voix haute. ESSAI TOUT SEUL : un « faux devant »
   crie leurs symboles au bout d'un moment (réglable dans la pause, ou au bouton).
   (R) = Romain ; (C) = choix de Claude, à régler en jouant. Les règles du combat de la phase 1 ne changent pas (les golems, l'ombre, la dague…). */
const P2P={
  escouade:30,maxEsc:4,                      /* (R) une nouvelle escouade toutes les 30 s ; quatre au plus dans la salle, la suivante attend derrière la porte */
  niveau:40,                                 /* (C) les escouades se durcissent toutes les 40 s d'un même tiers (R : « de plus en plus compliquées au fur et à mesure du temps ») */
  devant:90,                                 /* (C) le faux devant crie ses symboles au bout de 90 s (réglable dans la pause ; 0 = au bouton) */
  donne:7,                                   /* (C) le temps que les trois de devant mettent à taper le code du Pisteur */
  aura:20,                                   /* (C) 20 points par seconde dans l'aura de feu (R : « elle l'empêche de s'approcher ») */
  armure:200,                                /* (R) 200 points à la dague (10 s à 20 points par seconde), à chaque tiers */
  mort:10,                                   /* (R) il revient au bout de 10 s, dans l'ombre */
  vague:{annonce:2.6,front:30,tic:10,tous:0.3,max:120,fr:0.35,v:9,brule:1.6},   /* (R) prévenu par ceux de devant ; (R, 6 déc., 17 h 56) les gardes aussi s'abritent, sinon le feu les blesse.
     (R, 8 déc.) à l'heure de la vague de ceux de devant (la partition) ; (C) 2,6 s de préavis ; la nappe suit sa vidéo (salle/feu/feu.json : quand la lave
     arrive et quand elle repart, case par case, image par image).
     (R, 8 déc., 12 h 57) les mêmes dégâts que chez ceux de devant : « le front de la flamme, on se prend 30 d'un coup ; après, c'est des tics de 10, assez
     rapprochés » ; « si on se prend toute la flamme sans pouvoir se cacher, ça fait 120 en tout : on meurt » ; « si on s'est pris le front et que, direct
     derrière, on s'est caché : 30, ou 30 et 1 ou 2 tics de 10, 50 » ; « ressorti trop tôt : que des tics de 10 » ; « la même chose sur les ennemis ».
     front : 30 (une fois par vague) quand le bord de la lave passe sur lui (fr : (C) 0,35 s, le temps que le bord passe) ; tic : 10 toutes les 0,3 s (C)
     dans la lave derrière le bord ; 120 au plus par vague */
  orbe:{tous:[22,32],vie:10,bonus:20,boom:20,rayon:2.4,premiere:12},   /* (R) 10 s avant d'exploser (20 points), sa dague ×2 pendant 20 s ; (C) une orbe toutes les 22 à 32 s */
  danse:{dure:20,n:5,w:3.6,alerte:0.6,degat:30,motif:[0,1,2,3,4,3,2,1,0]},   /* (R) 20 s, 30 par anneau, les gardes dansent aussi ; (R, 8 déc.) en même temps que chez ceux de devant (la partition) ; (C) 5 anneaux de 3,6 pas */
  transfo:2.2,                               /* (le GO d'un tiers : Grosbec se relève 2,2 s, comme chez ceux de devant — essai-3d P2R.transfo) */
  colosse:0.5                                /* (R) un seul colosse, au milieu du troisième tiers */
};
const SYMS=PARTITION.SYMS;   /* (les mêmes que ceux de devant : la partition commune) */
const PART=PARTITION;
const HEROS=[{n:'Barde',e:'🎸'},{n:'Sage',e:'🦉'},{n:'Alchimiste',e:'⚗️'}];
/* les escouades de chaque tiers, de la plus simple à la plus dure (C) ; « mortier » : il prend un poste */
const ESCOUADES={
  1:[['chien','chien'],['dalle','javelot'],['faucheur','chien'],['chien','chien','chien'],['belier','javelot'],['dalle','faucheur','javelot'],['belier','repare','faucheur'],['mortier','dalle','javelot'],['belier','belier','repare']],
  2:[['dalle','javelot','chien'],['faucheur','chien','chien'],['belier','javelot','repare'],['dalle','faucheur','javelot'],['chien','chien','chien','javelot'],['mortier','dalle','belier'],['dalle','faucheur','repare','javelot'],['mortier','mortier','dalle','faucheur']],
  3:[['cuirasse','javelot'],['cuirasse','chien','chien'],['dalle','cuirasse','javelot'],['cuirasse','faucheur','repare'],['cuirasse','cuirasse','javelot'],['belier','cuirasse','repare','chien'],['mortier','cuirasse','dalle']]
};
const ROUTES_P2=['C','A','B','F','D','E'];
/* le temple, en coordonnées du jeu (X = x + DX) : salle/temple.py */
const TP=(()=>{const T=MO.temple,g=T.grosbec;return{gx:g.x+DX,gy:g.y,porte0:g.porte[0]+DX,porte1:g.porte[1]+DX,aura:T.aura,
  ax:g.x+DX,ay:0.8,                                                    /* (le bas de la porte, dans la salle : d'où part le feu) */
  cx:T.console.ici[0]+DX,cy:T.console.ici[1],cr:T.console.r,
  lo:[T.lanternes.or_[0]+DX,T.lanternes.or_[1]],lr:[T.lanternes.rouge[0]+DX,T.lanternes.rouge[1]],
  dep:[T.niche.depart[0]+DX,T.niche.depart[1]],
  cristal:{x:T.cristal.x+DX,y:T.cristal.y},elyra:{x:T.elyra.x+DX,y:T.elyra.y}};})();
/* le dos de l'armure : une cible pour la dague, quand le code est tapé (comme un golem, mais il n'est pas dans G) */
const ARMD={type:'colosse',nom:'armure',T:{h:5.5,armure:false,reac:9,r:1.3},x:TP.gx,y:0.95,z:0,r:1.25,hp:200,max:200,etat:'normal',fantome:false,flash:0,grp:-1,su:{x:0,y:0},suT:0,mode:'ronde',sonne:0,reagit:0,excl:0,armureP2:true};
const PH2={tiers:1,etat:'chasse',tT:0,escT:2,sym:null,symT:-9,saisie:[],code:null,donneT:0,transT:0,mortT:0,auraK:1,auraTic:0,etourdi:0,
  vg:null,avert:0,orbe:null,orbeT:12,bonusT:0,danse:null,colosse:false,ouvert:false,rangEsc:0,nRoute:0,porteN:0,
  go:null,hor:0,part:null,iv:0,id:0,aQuatre:true,suivant:1,
  stats:{erreurs:0,morts:0,tiers:[],debut:0},fini:false,cris:[],message:null,flashC:0,flashErr:0};
window.PH2=PH2;window.TP=TP;window.ARMD=ARMD;

/* ---------------- l'horloge commune : les secondes vraies depuis le GO (pas le temps du jeu) ---------------- */
function p2Go0(){PH2.go=performance.now();PH2.hor=0;}
function p2Horloge(now){if(!fige&&PH2.go!=null)PH2.hor=(now-PH2.go)/1000;}   /* (appelée à chaque image ; en essai figé, majVagues l'avance avec le jeu) */
try{const a=localStorage.getItem('p2pisteur_aquatre');if(a!==null)PH2.aQuatre=a==='1';}catch(e){}
/* le code que la console attend : les symboles du Barde, du Sage et de l'Alchimiste (la partition) */
const p2Attendu=()=>{const S=PART.partition(PH2.tiers).symboles;return[S.barde,S.sage,S.alchimiste];};

/* ---------------- LA BATAILLE DEHORS (Romain, 8 déc., 11 h 49) : « les voix de Grosbec : vu que tout est calculé à l'avance, tu dois pouvoir avoir la
   timeline ; j'aimerais qu'on entende la voix, mais un petit peu étouffée, sauf quand il fait son feu : là, un petit peu plus clair, pas beaucoup » ;
   « certains bruitages de sorts, pour qu'on comprenne qu'il y a une bataille dehors ». Ses vraies phrases (celles de la page de ceux de devant :
   essai-3d/site/sons) aux heures de la partition commune — elles tombent en même temps que sur les tablettes de devant : l'appel des cristaux,
   « Brûlez ! » (plus clair), la danse, le début de chaque tiers, la fin ; et, entre deux, ses cris et les sorts des trois de devant, au hasard
   (ceux-là ne sont pas les mêmes que chez eux : chez eux aussi, ces attaques-là sont tirées au hasard). Tout passe derrière un mur : un filtre qui
   ne garde que les graves (voix : 1 100 Hz ; son feu : 2 000 Hz ; les sorts, plus loin : 800 Hz). Rien avant le premier toucher (le navigateur). */
const DEHORS=(()=>{
  const V={brulez:['voix-brulez1','voix-brulez2'],ciel:['voix-ciel1'],dansez:['voix-dansez1','voix-dansez2','voix-dansez3'],approchez:['voix-approchez1','voix-approchez2','voix-approchez3'],
    assez:['voix-assez1'],payer:['voix-payer1'],fin:['voix-fin1'],aie:['voix-aie1','voix-aie2','voix-aie3','voix-aie4'],enerve:['voix-enerve1','voix-enerve2','voix-enerve3'],
    rire:['voix-rire1','voix-rire2','voix-rire3','voix-rire4','voix-rire5','voix-rire7'],effort:['voix-effort1','voix-effort2','voix-effort3','voix-effort4'],
    moque:['voix-moque1','voix-moque2','voix-moque3','voix-moque4'],rireFort:['voix-rireFort1','voix-rireFort2','voix-rireFort3']};
  const SORTS=['partFeu','partGlace','eclateFeu','eclateGlace','impactFeu','impactGlace','alchImpactFeu','alchImpactGlace','sagePartFeu','sagePartGlace','bardePart','coupBoum','coupBoum2'];
  const EVT=['cristauxAppel','vagueAnnonce','vague','rocheImpact','rocheImpact2','rocheImpact3','cristalChute','cristalBrise','cristalBrise2','doigtsBoum'];
  const NOMS=[].concat(...Object.values(V),SORTS,EVT);
  const B={},JOUES=[];let ac=null,sortie=null,voixFin=0,sortT=3,criT=12;
  const hasard=L=>L[Math.floor(Math.random()*L.length)];
  /* les fichiers sont lus dès le chargement de la page ; décodés au premier toucher (quand le navigateur permet le son) */
  const BRUT={};for(const n of NOMS)fetch('sons/'+n+'.mp3').then(r=>r.ok?r.arrayBuffer():Promise.reject(r.status)).then(b=>{BRUT[n]=b;if(ac)decoder(n);}).catch(()=>{});
  function decoder(n){const b=BRUT[n];if(!b||B[n])return;BRUT[n]=null;new Promise((ok,non)=>{const q=ac.decodeAudioData(b,ok,non);if(q&&q.then)q.then(ok,non);}).then(x=>{B[n]=x;}).catch(()=>{});}
  function preparer(){
    if(sortie||!window.P2AC)return;ac=window.P2AC;sortie=ac.createGain();sortie.gain.value=1;sortie.connect(ac.destination);
    for(const n of NOMS)decoder(n);
  }
  function jouer(n,o){
    o=o||{};preparer();const x=B[n];if(!x||!ac||!sonOn||demo)return 0;
    const t=ac.currentTime+0.02+(o.apres||0),s=ac.createBufferSource();s.buffer=x;
    const lp=ac.createBiquadFilter();lp.type='lowpass';lp.frequency.value=o.lp||1100;lp.Q.value=0.6;
    const hp=ac.createBiquadFilter();hp.type='highpass';hp.frequency.value=90;
    const g=ac.createGain();g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(o.vol||0.8,t+0.03);
    s.connect(lp);lp.connect(hp);hp.connect(g);g.connect(sortie);s.start(t);JOUES.push([n,+(o.lp||1100)]);if(JOUES.length>60)JOUES.shift();return x.duration+(o.apres||0);
  }
  function voix(nom,o){   /* une phrase ou un cri : jamais deux voix à la fois ; une phrase de la partition passe avant un cri */
    o=o||{};preparer();if(!ac)return false;const t=ac.currentTime;if(t<voixFin&&!o.fort)return false;
    const L=V[nom].filter(n=>B[n]);if(!L.length){if(o.attendre&&(o.essais=(o.essais||0)+1)<16)setTimeout(()=>voix(nom,o),200);return false;}   /* (pas encore décodée : on réessaie un moment) */
    const d=jouer(hasard(L),{lp:o.clair?2000:1100,vol:o.clair?1.0:0.85,apres:o.apres});if(d)voixFin=t+d+0.3;return !!d;
  }
  function sort(n,o){o=o||{};return jouer(n,{lp:o.lp||800,vol:o.vol||0.45,apres:o.apres});}
  /* entre deux : la bataille continue, dehors (pas quand tout est figé, ni pendant son étourdissement : les trois de devant sont sous sa bulle) */
  function pas(dt){
    if(!ac||PH2.fini||PH2.etat!=='chasse')return;
    if((sortT-=dt)<=0){sortT=2.2+Math.random()*4.5;sort(hasard(SORTS.concat(PH2.tiers===3?['doigtsBoum']:[])),{vol:0.18+Math.random()*0.3,lp:650+Math.random()*400});}
    if((criT-=dt)<=0){criT=14+Math.random()*16;voix(hasard(['rire','effort','moque','enerve','rire']));}
  }
  return {voix,sort,pas,preparer,JOUES,get charges(){return Object.keys(B).length;},get total(){return NOMS.length;}};   /* (JOUES, charges : pour les essais) */
})();
/* ses phrases, à l'heure de la partition (les mêmes secondes que sur les tablettes de devant) */
function p2Dehors(dt){
  DEHORS.pas(dt);const Pt=PH2.part;if(!Pt)return;const S=PH2.sons||(PH2.sons={c:0,v:0,f:0,d:0,tiers:0});
  if(S.tiers!==PH2.tiers){Object.assign(S,{c:0,v:0,f:0,d:0,tiers:PH2.tiers});}
  const ok=PH2.etat==='chasse',L=Pt.vagues,h=PH2.hor,pret=(t)=>h>=t&&h-t<1.2;
  while(S.c<L.length&&h>=L[S.c].cristaux){if(ok&&pret(L[S.c].cristaux)){DEHORS.voix('ciel',{fort:true});DEHORS.sort('cristauxAppel',{lp:900,vol:0.5});DEHORS.sort('cristalChute',{apres:1.9,vol:0.4});
    DEHORS.sort('rocheImpact',{apres:2.6,vol:0.45});DEHORS.sort('rocheImpact2',{apres:3.2,vol:0.4});DEHORS.sort('rocheImpact3',{apres:3.9,vol:0.35});}S.c++;}
  while(S.v<L.length&&h>=L[S.v].vague){if(ok&&pret(L[S.v].vague)){DEHORS.voix('brulez',{fort:true,clair:true});DEHORS.sort('vagueAnnonce',{lp:1600,vol:0.5});}S.v++;}   /* (son feu : un peu plus clair) */
  while(S.f<L.length&&h>=L[S.f].feu){if(ok&&pret(L[S.f].feu)){DEHORS.sort('vague',{lp:1800,vol:0.55});DEHORS.sort(Math.random()<0.5?'cristalBrise':'cristalBrise2',{apres:4.6,vol:0.35});}S.f++;}
  const D=Pt.danses;while(S.d<D.length&&h>=D[S.d]){if(ok&&pret(D[S.d]))DEHORS.voix('dansez',{fort:true});S.d++;}
}

/* ---------------- les escouades ---------------- */
function escVivantes(){let n=0;for(const b of renforts){if(b.morte)continue;if(G.some(g=>g.grp===b.id&&g.etat!=='mort')||file.some(s=>s.spec.grp===b.id))n++;else b.morte=true;}return n;}
function lancerEscouade(liste,force){
  if(!liste){
    const L=ESCOUADES[PH2.tiers],k=Math.min(L.length-1,Math.floor(PH2.tT/P2P.niveau)+PH2.rangEsc);
    /* (C) pas deux fois de suite la même : on prend celle du niveau, ou celle d'avant */
    let i=k;if(PH2.derEsc===i&&i>0)i--;PH2.derEsc=i;liste=L[i];
  }
  const postes=Object.values(MO.postes);
  /* (8 déc., R 12 h 40 : « toujours le même combat ») le poste du mortier : tiré de la graine de l'escouade (le même à chaque partie) */
  const rE=PART.alea(((PART.FIXE||1)*7919+PH2.tiers*104729+(PH2.stats.escouades||0)*15485863)>>>0);
  const m=liste.map(t=>t==='mortier'?{t:'mortier',poste:postes[Math.floor(rE()*postes.length)],a:Math.PI/2}:t);
  const porte=(PH2.porteN++%2)?'p2':'p1',route=ROUTES_P2[PH2.nRoute++%ROUTES_P2.length];
  lancerGroupe({porte,route,m});
  PH2.stats.escouades=(PH2.stats.escouades||0)+1;
}

/* ---------------- les tiers ---------------- */
function debutTiers(n){
  Object.assign(PH2,{tiers:n,etat:'chasse',tT:0,escT:1.2,sym:null,saisie:[],code:null,donneT:0,transT:0,etourdi:0,vg:null,avert:0,orbe:null,danse:null,colosse:false,rangEsc:0,derEsc:-1,
    part:PART.partition(n),iv:0,id:0});
  if(PH2.go==null)p2Go0();   /* (l'heure du tiers part de son GO ; « Essai : tiers suivant » repart de maintenant) */
  PH2.orbeT=n===2?P2P.orbe.premiere:1e9;PH2.nOrbe=0;
  ARMD.hp=ARMD.max=P2P.armure;ARMD.etat='normal';
  P.cartes={fleche:1,sifflet:1,cape:1};                                 /* (C) les trois cartes dorées reviennent à chaque tiers */
  PH2.stats.tiers.push({debut:tReel});
  bandeau={a:`Tiers ${n} / 3`,b:'',t:tReel};
  if(window.P3D&&P3D.tiers)P3D.tiers(n);
  DEHORS.voix(n===1?'approchez':n===2?'assez':'payer',{fort:true,apres:n===1?0.6:0,attendre:true});   /* (chez ceux de devant aussi, au début de chaque tiers) */
  p2Ecrans();majBoutons();
}
/* (remplace la vague du combat de la phase 1 : demarrer(i) commence au tiers i + 1) */
function demarrerVague(i){
  vague=0;phase='vague';phaseT=0;file=[];tVague=0;groupesFaits=0;renforts=[];debutFait=true;dernierPlaquage=-9;
  P.lentT=0;if(BLOQUE[P.etat]){P.etat='libre';P.t=0;}
  if(OBS.some(o=>o.plantee)){OBS=OBS.filter(o=>!o.plantee);majGrille();}
  javs=[];obus=[];leurres=[];
  PH2.stats={erreurs:0,morts:0,tiers:[],debut:tReel,escouades:0};PH2.fini=false;PH2.mortT=0;PH2.bonusT=0;PH2.flashErr=0;
  /* il entre dans le temple par son abri, en bas à droite, dans l'ombre */
  P.x=TP.dep[0];P.y=TP.dep[1];P.lx=P.x;P.ly=P.y;P.vx3=null;P.fa=-Math.PI/2;P.ombre=true;P.ombreCD=0;P.fondu=1;
  P.bandages=REG.bandage.nb;
  p2Go0();debutTiers(i+1);   /* (le bouton de départ : le GO du premier tiers, en même temps sur les quatre tablettes) */
}
function passerVague(){   /* (la pause : « essai, tiers suivant ») */
  for(const g of G)if(g.etat!=='mort'){g.etat='mort';g.t=0;g.zone=null;}file=[];for(const b of renforts)b.morte=true;javs=[];obus=[];
  if(PH2.tiers<3){p2Go0();debutTiers(PH2.tiers+1);}else p2Victoire();
}

/* ---------------- les trois de devant (faux) : leurs symboles, puis le code du Pisteur ---------------- */
function p2Crier(){
  if(PH2.sym||PH2.etat!=='chasse')return;
  const c=p2Attendu();   /* (les mêmes que sur les tablettes de devant : la partition) */
  PH2.sym=c;PH2.symT=tReel;son('choix');son('or');p2Ecrans();
  if(!PH2.ouvert)texte(P.x,P.y,2.5,'À la console !','#8ff0ff');   /* (6 déc. : « ne pas savoir quoi faire du code ») */
}
function p2Taper(s){
  if(!PH2.ouvert||!(PH2.sym||PH2.aQuatre)||PH2.etat!=='chasse'||PH2.saisie.length>=3)return;   /* (à quatre : la console attend toujours ; on lui dit les symboles) */
  PH2.saisie.push(s);son('clic');
  if(PH2.saisie.length===3){
    if(PH2.saisie.join('')===p2Attendu().join(''))p2CodeBon();
    else{
      /* (R) « à chaque erreur, ça fait apparaître une nouvelle vague » : une escouade de plus, tout de suite, et plus dure (au-delà des quatre) */
      PH2.stats.erreurs++;PH2.flashErr=1;PH2.saisie=[];son('refus');son('renfort',TP.cx,TP.cy);secousse(5);texte(P.x,P.y,2.3,'✗','#ff6a5a');
      PH2.rangEsc++;lancerEscouade(null,true);PH2.escT=Math.max(PH2.escT,8);
    }
  }
  p2Ecrans();
}
function p2Effacer(){if(PH2.saisie.length){PH2.saisie.pop();p2Ecrans();}}
function p2CodeBon(){
  /* le code est bon : l'aura tombe, Grosbec est étourdi, plus aucune escouade nouvelle (celles qui sont là restent) */
  PH2.etat='frappe';PH2.saisie=[];PH2.etourdi=1;PH2.flashC=1;PH2.escT=1e9;PH2.avert=0;
  if(PH2.vg&&PH2.vg.t<0)PH2.vg=null;if(PH2.danse)p2FinDanse();
  ARMD.hp=ARMD.max=P2P.armure;
  son('choix');son('gColosse2');secousse(8);flashB=0.4;texte(P.x,P.y,2.4,'✓','#9fe6c0');
  PH2.stats.tiers[PH2.stats.tiers.length-1].code=tReel;
  if(window.P3D&&P3D.etourdi)P3D.etourdi();
  DEHORS.voix('enerve',{fort:true});
  p2Ecrans();
}
function blesserArmure(dmg,src){
  if(PH2.etat!=='frappe'||ARMD.hp<=0)return false;
  ARMD.hp=Math.max(0,ARMD.hp-dmg);ARMD.flash=1;stats.degats+=dmg;
  texte(ARMD.x+rnd(-0.4,0.4),ARMD.y,3.2,'−'+dmg,src==='embuscade'?'#d6c4ff':'#fff2c0');
  etincelles(ARMD.x+rnd(-0.5,0.5),ARMD.y,rnd(1.6,3.4),src==='embuscade'?'#d6c4ff':'#ffd080',8);
  son(src==='embuscade'?'assassin':'dague'+clamp(P.rangCoup||1,1,3),ARMD.x,ARMD.y);hitstop=Math.max(hitstop,0.04);
  if(window.P3D&&P3D.touche)P3D.touche();
  if(Math.random()<0.3)DEHORS.voix('aie');   /* (la dague dans son dos : un « aïe » étouffé, pas à chaque coup) */
  if(ARMD.hp<=0)p2Donne();
  return true;
}
function p2Donne(){
  /* les 200 points : son code à lui (la partition : celui que ceux de devant attendent). (R, 8 déc.) « Dès qu'il a détruit Grosbec, il y a tout
     qui s'arrête, et tout le monde doit se resynchroniser » : le jeu se fige ; il crie son code ; quand tout le monde l'a tapé, GO, tous ensemble */
  PH2.etat='amis';PH2.code=PART.partition(PH2.tiers).pisteur.slice();PH2.donneT=P2P.donne;son('victoire');secousse(10);flashB=0.6;
  PH2.ouvert=false;PH2.saisie=[];
  PH2.stats.tiers[PH2.stats.tiers.length-1].frappe=tReel;
  if(window.P3D&&P3D.brise)P3D.brise(PH2.tiers);
  DEHORS.voix('rireFort',{fort:true,apres:0.4});
  p2Ecrans();
}
function p2Go(){   /* le bouton GO (au « 3, 2, 1… GO ! ») : l'heure du tiers suivant part d'ici, sur les quatre tablettes */
  if(PH2.etat!=='amis')return false;
  PH2.stats.tiers[PH2.stats.tiers.length-1].fin=tReel;p2Go0();PH2.code=null;
  if(PH2.tiers>=3){p2Victoire();return true;}
  /* entre deux tiers : Grosbec se relève, gronde ; le tiers suivant commence (2,2 s : comme chez ceux de devant) */
  PH2.etat='transfo';PH2.transT=P2P.transfo;PH2.etourdi=0;son('gColosse4');secousse(6);
  if(window.P3D&&P3D.colere)P3D.colere();
  p2Ecrans();return true;
}
const p2CodeTape=p2Go;   /* (l'ancien nom, pour les essais) */
function p2Victoire(){
  PH2.etat='fin';PH2.fini=true;phase='fin';phaseT=0;PH2.code=null;PH2.etourdi=0;sortirOmbre('fin');
  for(const g of G)if(g.etat!=='mort'){g.etat='mort';g.t=0;g.zone=null;}
  if(window.P3D&&P3D.tombe)P3D.tombe();
  DEHORS.voix('fin',{fort:true});
  son('gColosse5');secousse(14);flashB=0.8;p2Ecrans();
  finDans=4.2;son('victoire');musique(false);
}

/* ---------------- la mort : 10 s, il garde ce qu'il a fait, il revient dans l'ombre, dans son abri ---------------- */
function tomber(){
  P.hp=0;P.etat='aterre';P.t=0;P.z=0;P.tampon=0;P.saigne=[];P.capeT=0;son('chute');stats.chutes++;vibrer([160,70,260]);
  PH2.mortT=P2P.mort;PH2.stats.morts++;PH2.ouvert=false;PH2.saisie=[];
  if(PH2.orbe&&PH2.orbe.porte)PH2.orbe=null;                       /* (l'orbe qu'il portait s'éteint) */
  p2Ecrans();
}
function p2Relever(){
  Object.assign(P,{x:TP.dep[0],y:TP.dep[1],z:0,hp:P.max,etat:'libre',t:0,saigne:[],lentT:0,vx3:null,fa:-Math.PI/2,ombre:true,ombreCD:0,rang:1});P.lx=P.x;P.ly=P.y;
  /* les golems le perdent : il est revenu dans l'ombre, loin d'eux */
  for(const g of G){g.voit=false;g.rem=0;g.hes=0;g.rue=-9;if(g.mode==='chasse'||g.mode==='fouille'){g.mode='ronde';g.ch=null;g.bruit=false;}}
  grpVoit={};piste=[];pisteBase=0;nVoient=0;
  eclatOmbre(P.x,P.y,0.6);son('ombre');majBoutons();p2Ecrans();
}

/* ---------------- la vague de flammes (tiers 1 et 2) : depuis les pieds de Grosbec, à travers toute la salle ---------------- */
/* Les abris (Romain, 8 déc., 12 h 57 : « les zones safe sont trop grosses […] fais des zones comme en triangle, comme dans la phase 2 des autres,
   derrière les cristaux ; et beaucoup plus petites ») : derrière chaque objet haut (les colonnes, les statues, les paravents, le cristal, Elyra, les
   braseros, les lanternes, la console), vu des pieds de Grosbec, une goutte couchée — ronde contre l'objet, elle s'affine en pointe en s'éloignant :
   la forme des abris derrière les cristaux de ceux de devant (essai-3d : formeAbri), à la taille de l'objet. Les objets bas (bancs, vasques, la
   balustrade) ne protègent pas. (C) la tête : la demi-largeur de l'objet vu de Grosbec (de 0,45 à 0,95 pas) ; la pointe : 4 fois plus loin (de 1,6
   à 3,2 pas). Une colonne : environ un pas carré où se tenir, trois fois moins qu'avant. */
let ABRIS=null;
function calculerAbris(){
  ABRIS=[];
  for(const o of OBS){
    if(!o.haut||o.plantee)continue;
    const ux0=o.x-TP.ax,uy0=o.y-TP.ay,L=hyp(ux0,uy0);if(L<0.5)continue;
    const ux=ux0/L,uy=uy0/L,hw=o.c?o.r:(Math.abs(o.w*uy)+Math.abs(o.d*ux))/2,hd=o.c?o.r:(Math.abs(o.w*ux)+Math.abs(o.d*uy))/2;
    const Rh=clamp(hw,0.45,0.95);
    ABRIS.push({id:ABRIS.length,nom:o.nom||o.k||'',x:o.x,y:o.y,ux,uy,Rh,Lt:clamp(Rh*4,1.6,3.2),off:hd*0.5});
  }
}
function formeAbri(A,x,y){   /* < 0 : dedans (en pas) */
  const vx=x-A.x,vy=y-A.y,al=vx*A.ux+vy*A.uy-A.off,pe=Math.abs(vx*A.uy-vy*A.ux);
  return al<0?Math.hypot(al,pe)-A.Rh:Math.max(pe-A.Rh*Math.pow(Math.max(0,1-al/A.Lt),0.85),al-A.Lt);
}
function abriD(x,y){if(!ABRIS)calculerAbris();let d=9;for(const A of ABRIS){const v=formeAbri(A,x,y);if(v<d)d=v;}return d;}
/* dans quel abri (son numéro), ou −1 ; (C) on y est jusqu'à 0,05 pas de son bord : le bord dessiné est un peu en dedans (on n'y croit jamais à tort) */
function abriDe(x,y){if(!ABRIS)calculerAbris();let b=-1,bd=0.05;for(const A of ABRIS){const v=formeAbri(A,x,y);if(v<bd){bd=v;b=A.id;}}return b;}
function abrite(x,y){return abriDe(x,y)>=0;}
/* (C) un garde compte comme à l'abri jusqu'à 0,2 pas du bord (son corps déborde ; l'objet le repousse un peu) : sinon, dans un si petit abri,
   il en ressortait sans cesse */
const GMARGE=0.2;
function abriG(g){if(!ABRIS)calculerAbris();let b=-1,bd=GMARGE;for(const A of ABRIS){const v=formeAbri(A,g.x,g.y);if(v<bd){bd=v;b=A.id;}}return b;}
/* la lave de sa vidéo, là (x, y : le jeu), s secondes après que le feu est parti : 0 rien ; 1 le bord de la lave passe (le front) ; 2 la lave,
   derrière le bord (salle/feu/feu.json : quand la lave arrive et quand elle repart, case par case — lu image par image sur la vidéo) */
const FEU=MO.feu||null;
function feuIci(x,y,tw){
  const V=P2P.vague;
  if(!FEU){const d=hyp(x-TP.ax,y-TP.ay),a=d/V.v;return y<TP.ay-0.1||tw<a||tw>a+V.brule?0:tw<a+V.fr?1:2;}
  const i=Math.floor((x-DX-FEU.x0)/FEU.pas),j=Math.floor((y-FEU.y0)/FEU.pas);
  if(i<0||j<0||i>=FEU.nx||j>=FEU.ny)return 0;
  const k=j*FEU.nx+i,a=FEU.arr[k];if(a<0||tw<a||tw>FEU.fin[k])return 0;
  return tw<a+V.fr?1:2;
}
function feuEn(x,y,tw){return feuIci(x,y,tw)>0;}
/* le feu sur quelqu'un (le Pisteur ou un garde) : o.f (ce qu'il a pris du feu), o.f30 (le front pris), o.ft (le dernier tic) ; rend les dégâts à faire */
function brulure(o,ici,h){
  const V=P2P.vague;if(!ici||(o.f||0)>=V.max)return 0;
  if(ici===1&&!o.f30){o.f30=true;o.ft=h;const d=Math.min(V.front,V.max-(o.f||0));o.f=(o.f||0)+d;return d;}
  if(o.ft==null||h-o.ft>=V.tous-1e-6){o.ft=o.ft!=null&&h-o.ft<V.tous*2?o.ft+V.tous:h;const d=Math.min(V.tic,V.max-(o.f||0));o.f=(o.f||0)+d;return d;}
  return 0;
}
function majVagueFeu(dt){
  const V=P2P.vague,Pt=PH2.part;
  if(Pt&&PH2.tiers<3&&!PH2.vg){
    /* (R, 8 déc.) à l'heure de la vague de ceux de devant : le préavis 2,6 s avant que le feu parte ; un rendez-vous manqué de loin passe */
    const L=Pt.vagues;while(PH2.iv<L.length&&PH2.hor-L[PH2.iv].feu>PART.R.retard){PH2.iv++;PH2.avert=0;}
    const w=L[PH2.iv],ok=PH2.etat==='chasse';
    if(w&&ok&&!PH2.avert&&PH2.hor>=w.feu-V.annonce&&PH2.hor<w.feu){PH2.avert=1;son('alerte');son('gColosse1');if(window.P3D&&P3D.pied)P3D.pied();p2Ecrans();}   /* (R) ceux de devant crient « Pisteur, cache-toi ! » */
    if(w&&PH2.hor>=w.feu){PH2.iv++;const a=PH2.avert;PH2.avert=0;
      if(ok&&a>=0){PH2.vg={t:PH2.hor-w.feu,h0:w.feu,n:PH2.iv,P:{}};son('zonde');secousse(7);p2Ecrans();}}
  }
  const W=PH2.vg;if(!W)return;
  W.t=W.h0!=null?Math.max(W.t,PH2.hor-W.h0):W.t+dt;const tw=W.t;   /* (le feu suit l'heure commune, pas le temps du jeu : sur un appareil qui rame, il ne traîne pas et la nappe suivante n'est pas perdue) */
  const libre=P.etat!=='aterre'&&P.etat!=='saut'&&P.etat!=='sautOmbre'&&!abrite(P.x,P.y),ici=libre?feuIci(P.x,P.y,tw):0;
  W.brule=ici>0;W.front=ici===1;
  { const d=brulure(W.P,ici,tw);if(d>0){W.pris=W.P.f;blesserP(d,{nom:'flammes',sx:TP.ax,sy:TP.ay});if(d>=V.front)secousse(5);} }
  /* (R) les gardes pris dans le feu, hors d'un abri : les mêmes dégâts */
  for(const g of G){
    if(!vivant(g)||g.fantome||(g.z||0)>0.3)continue;
    const gi=abriG(g)>=0?0:feuIci(g.x,g.y,tw);if(!g.feu||g.feu.n!==W.n)g.feu={n:W.n};
    const d=brulure(g.feu,gi,tw);if(d>0){stats.brules=(stats.brules||0)+d;blesserG(g,d,'flammes');}
  }
  if(tw>=(FEU?FEU.duree:4)-0.05){PH2.vg=null;for(const g of G){g.feu=null;g.abri=null;}if(ABRIP)for(const q of ABRIP)q.n=0;p2Ecrans();}
}
/* les gardes s'abritent aussi (Romain, 6 déc., 17 h 56 : « ils doivent se mettre aussi à l'abri, sinon ils se prennent les dégâts de la vague
   de feu »). Romain, 8 déc., 12 h 57 : « là, à chaque fois, ils s'arrêtent de se battre. Priorité, tu les fais aller dans les zones ; mais une
   fois dans les zones, si le héros est dans la même zone qu'eux, ils se battent ; s'ils ne sont pas dans la même zone et que ce sont des combats
   au corps à corps, ils restent dans la zone jusqu'à ce que la flamme se finisse ; mais le javelot, qui tire à distance, s'il est sur une zone
   où il voit le Pisteur, il peut lui tirer dessus ». Donc, dès le préavis :
   1. chacun file vers une place libre d'un abri (la plus proche ; une place par garde) ;
   2. dans son abri : si le Pisteur est dans le même abri, il se bat, comme d'habitude, sans en sortir ;
   3. sinon, le javelot et (C) le mortier, s'ils le voient, tirent sans bouger ; les autres attendent la fin du feu, tournés vers lui.
   (golems.js : appelée avant ses règles, comme la danse ; p2Garder, après : un garde qui se bat dans son abri n'en sort pas) */
let ABRIP=null;
function pointsAbri(){
  if(!ABRIS)calculerAbris();ABRIP=[];
  for(const A of ABRIS){
    const px=-A.uy,py=A.ux;
    for(let al=-A.Rh;al<A.Lt;al+=0.4)for(const pe of [0,-0.42,0.42,-0.84,0.84]){
      const x=A.x+A.ux*(A.off+al)+px*pe,y=A.y+A.uy*(A.off+al)+py*pe;
      if(formeAbri(A,x,y)<-0.08&&abriDe(x,y)===A.id&&!horsSalle(x,y,0.45)&&!obsEn(x,y,0.45,false))ABRIP.push({x,y,n:0,id:A.id});
    }
  }
}
const LOIN={javelot:1,mortier:1};
function p2Abri(g,dt){
  if(g.sonne>0||g.dort||g.boule||g.etat==='roule'||g.etat==='entre')return false;
  if(!ABRIP)pointsAbri();
  if(!g.abri){let best=null,bd=1e9;for(const q of ABRIP){const d=hyp(q.x-g.x,q.y-g.y)+(q.n>0?8+q.n*4:0);if(d<bd){bd=d;best=q;}}if(!best)return false;best.n++;g.abri=best;}
  const q=g.abri,d=hyp(P.x-g.x,P.y-g.y),ici=formeAbri(ABRIS[q.id],g.x,g.y)<GMARGE?q.id:-1;
  /* 1. il n'est pas encore dans son abri : il y court (un geste commencé s'arrête) */
  if(ici!==q.id){
    if(g.etat!=='normal'){g.etat='normal';g.t=0;g.zone=null;g.z=0;}
    allerBut(g,q.x,q.y,g.vit*1.4,dt,0.2);g.regC=g.fa;return true;
  }
  const pIci=P.etat==='mort'||P.etat==='aterre'?-2:abriDe(P.x,P.y);
  /* 2. le Pisteur est dans le même abri : il se bat (ses règles de toujours ; p2Garder le retient dans l'abri) */
  if(pIci===ici){
    if(!P.ombre){g.voit=true;g.rem=1;g.mode='chasse';g.su.x=P.x;g.su.y=P.y;g.suT=tReel;}
    g.p2zone=ici;g.p2x=g.x;g.p2y=g.y;return false;
  }
  /* 3. ailleurs : le javelot (et le mortier) qui le voit tire sans bouger ; un geste commencé finit sur place ; sinon, il attend */
  if((LOIN[g.type]&&g.voit)||g.etat!=='normal'){
    const x0=g.x,y0=g.y;IA[g.type](g,dt,d);g.x=x0;g.y=y0;
    if(g.etat==='recul'){g.etat='normal';g.t=0;}
    return true;
  }
  if(hyp(g.x-q.x,g.y-q.y)>0.2){allerBut(g,q.x,q.y,g.vit,dt,0.15);g.regC=g.fa;}
  else{g.bouge=false;
    /* (le javelot et le mortier guettent le Pisteur ; les autres regardent le feu passer) */
    g.regC=LOIN[g.type]&&d<13?Math.atan2(P.y-g.y,P.x-g.x):Math.atan2(TP.ay-g.y,TP.ax-g.x)+Math.sin(tReel*1.7+g.id*3)*0.3;tourner(g,g.regC,dt);}
  return true;
}
function p2Garder(g){   /* (après ses règles : il se battait dans son abri — il n'en sort pas tant que le feu court) */
  if(g.p2zone==null)return;
  if(formeAbri(ABRIS[g.p2zone],g.x,g.y)>=GMARGE){g.x=g.p2x;g.y=g.p2y;}
  g.p2zone=null;
}

/* ---------------- les orbes (tiers 2) : elles tombent devant Grosbec ; la lanterne de leur couleur ; la dague ×2 ---------------- */
function majOrbes(dt){
  const O=P2P.orbe;
  if(PH2.bonusT>0)PH2.bonusT=Math.max(0,PH2.bonusT-dt);
  if(PH2.tiers===2&&PH2.etat==='chasse'&&!PH2.orbe){
    PH2.orbeT-=dt;
    if(PH2.orbeT<=0){
      /* (8 déc., R 12 h 40 : « toujours le même combat ») la couleur, la place et l'attente de la suivante : tirées de la graine de l'orbe */
      PH2.nOrbe=(PH2.nOrbe||0)+1;const rO=PART.alea(((PART.FIXE||1)*31+PH2.nOrbe*2654435761)>>>0),entreO=(a,b)=>a+rO()*(b-a);
      const coul=rO()<0.5?'or':'rouge';
      for(let k=0;k<60;k++){
        const a=entreO(0.35,Math.PI-0.35),r=entreO(TP.aura+1.3,TP.aura+4.2),x=TP.ax+Math.cos(a)*r,y=TP.ay+Math.sin(a)*r;
        if(horsSalle(x,y,0.6)||obsEn(x,y,0.6,false))continue;
        PH2.orbe={x,y,z:6,coul,t:0,porte:false};son('or');if(window.P3D&&P3D.lache)P3D.lache();break;
      }
      PH2.orbeT=entreO(O.tous[0],O.tous[1]);
    }
  }
  const B=PH2.orbe;if(!B)return;
  B.t+=dt;B.z=Math.max(0,6-B.t*9);
  if(B.porte){B.x=P.x;B.y=P.y;B.z=2.3;}
  else if(B.z<=0&&P.etat!=='aterre'&&hyp(P.x-B.x,P.y-B.y)<0.9){B.porte=true;son('prise');texte(P.x,P.y,2.4,B.coul==='or'?'🟡':'🔴','#fff');}
  if(B.porte){
    for(const [L,c] of [[TP.lo,'or'],[TP.lr,'rouge']]){
      if(hyp(P.x-L[0],P.y-L[1])<1.6){
        if(c===B.coul){PH2.orbe=null;PH2.bonusT=O.bonus;son('soin');son('or');flashB=0.3;texte(P.x,P.y,2.6,'×2','#ffe08a');PH2.stats.orbes=(PH2.stats.orbes||0)+1;if(window.P3D&&P3D.lanterne)P3D.lanterne(c);}
        else p2OrbeBoum();
        return;
      }
    }
  }
  if(B.t>=O.vie)p2OrbeBoum();
}
function p2OrbeBoum(){
  const B=PH2.orbe;if(!B)return;PH2.orbe=null;
  son('impact',B.x,B.y);secousse(6);etincelles(B.x,B.y,1,B.coul==='or'?'#ffd060':'#ff5040',16);parts.push({k:'onde',x:B.x,y:B.y,z:0,ox:0,oy:0,vie:.4,max:.4,s:2.6});
  if(P.etat!=='aterre'&&hyp(P.x-B.x,P.y-B.y)<P2P.orbe.rayon)blesserP(P2P.orbe.boom,{nom:'orbe',sx:B.x,sy:B.y});   /* (R) elle passe à travers les colonnes */
  if(window.P3D&&P3D.orbeBoum)P3D.orbeBoum(B);
}

/* ---------------- la danse des anneaux (tiers 3) : les gardes dansent aussi ---------------- */
const anneauDe=(x,y)=>clamp(Math.floor((hyp(x-TP.ax,y-TP.ay)-TP.aura)/P2P.danse.w),0,P2P.danse.n-1);
function majDanse(dt){
  const D=P2P.danse;
  if(PH2.tiers===3&&PH2.part&&!PH2.danse){
    const L=PH2.part.danses;while(PH2.id<L.length&&PH2.hor-L[PH2.id]>PART.R.retard)PH2.id++;
    if(PH2.id<L.length&&PH2.hor>=L[PH2.id]&&PH2.etat!=='chasse')PH2.id++;   /* (étourdi : pas de danse) */
    else if(PH2.id<L.length&&PH2.hor>=L[PH2.id]){const tard=PH2.hor-L[PH2.id];PH2.id++;PH2.danse={t:tard,k:0,st:tard,explose:false,h0:L[PH2.id-1]};son('gColosse3');if(window.P3D&&P3D.sort)P3D.sort();
      for(const g of G){g.voit=false;g.rem=0;g.zone=null;if(g.mode==='chasse'||g.mode==='fouille'){g.mode='ronde';g.ch=null;}}   /* (R) ils oublient le Pisteur pour survivre */
      p2Ecrans();}
  }
  const Z=PH2.danse;if(!Z)return;
  const T=D.dure/D.motif.length,t1=Z.h0!=null?Math.max(Z.t,PH2.hor-Z.h0):Z.t+dt;Z.st+=t1-Z.t;Z.t=t1;   /* (l'heure commune, comme chez ceux de devant) */
  for(let n=0;n<D.motif.length&&PH2.danse;n++){   /* (une image très longue peut sauter plusieurs pas : chaque anneau éclate quand même) */
    if(!Z.explose&&Z.st>=T*D.alerte){
      Z.explose=true;son('zanneau');secousse(5);const sur=D.motif[Z.k];
      if(P.etat!=='aterre'&&P.etat!=='saut'&&P.etat!=='sautOmbre'&&anneauDe(P.x,P.y)!==sur)blesserP(D.degat,{nom:'anneaux',sx:TP.ax,sy:TP.ay});
      for(const g of G)if(vivant(g)&&g.z<0.2&&anneauDe(g.x,g.y)!==sur)blesserG(g,D.degat,'anneau');
    }
    if(Z.st>=T){Z.k++;Z.st-=T;Z.explose=false;if(Z.k>=D.motif.length){p2FinDanse();break;}}else break;
  }
}
function p2FinDanse(){PH2.danse=null;p2Ecrans();}
/* (golems.js : appelée pour chaque golem avant ses règles) pendant la danse, il file vers l'anneau qui ne va pas exploser */
function p2Danse(g,dt){
  const Z=PH2.danse;if(!Z||g.sonne>0||g.dort||g.boule||g.etat==='roule')return false;
  const D=P2P.danse,sur=D.motif[Math.min(Z.k+(Z.explose?1:0),D.motif.length-1)];
  if(g.etat!=='normal'){g.etat='normal';g.t=0;g.zone=null;g.z=0;}
  g.voit=false;
  const a=Math.atan2(g.y-TP.ay,g.x-TP.ax),R=TP.aura+(sur+0.5)*D.w;
  if(anneauDe(g.x,g.y)!==sur){allerBut(g,TP.ax+Math.cos(a)*R,TP.ay+Math.sin(a)*R,g.vit*1.25,dt,0.3);g.regC=g.fa;}
  else{g.regC=g.fa+Math.sin(tReel*2+g.id*5)*0.8;}
  return true;
}

/* ---------------- la boucle ---------------- */
function majVagues(dt){
  phaseT+=dt;
  for(let i=0;i<2;i++){alerteT[i]-=dt;alerte[i]=alerteT[i]>0?Math.min(1,alerte[i]+dt*5):Math.max(0,alerte[i]-dt*2.5);}
  for(const s of file)if(!s.fait&&phaseT>=s.quand){s.fait=true;apparaitre(s.type,s.ou,s.spec,s.i);}
  file=file.filter(s=>!s.fait);
  if(essai||phase!=='vague')return;
  tVague+=dt;PH2.tT+=dt;if(fige&&PH2.go!=null)PH2.hor+=dt;   /* (en essai figé, l'horloge commune avance avec le jeu) */
  if(P.bandages<50)P.bandages=REG.bandage.nb;                     /* (R) bandages illimités */
  if(PH2.mortT>0){PH2.mortT-=dt;if(PH2.mortT<=0)p2Relever();}
  PH2.flashC=Math.max(0,PH2.flashC-dt*1.5);PH2.flashErr=Math.max(0,PH2.flashErr-dt*1.8);
  /* le faux devant */
  if(PH2.etat==='chasse'&&!PH2.sym&&!PH2.aQuatre&&P2P.devant>0&&PH2.tT>=P2P.devant)p2Crier();   /* (seulement en essai tout seul) */
  /* les escouades : pas pendant qu'il est à terre (R : « les malus ne s'accumulent pas ») */
  if(PH2.etat==='chasse'&&PH2.mortT<=0){
    PH2.escT-=dt;
    if(PH2.escT<=0){if(escVivantes()<P2P.maxEsc){lancerEscouade();PH2.escT=P2P.escouade;}else PH2.escT=1.0;}
    if(PH2.tiers===3&&!PH2.colosse&&PH2.tT>=Math.max(20,P2P.devant*P2P.colosse)){PH2.colosse=true;lancerEscouade(['colosse','repare'],true);son('colosseArrive');}
  }
  /* l'aura de feu */
  PH2.auraK+=((PH2.etat==='chasse'||PH2.etat==='transfo'?1:0)-PH2.auraK)*Math.min(1,dt*(PH2.etat==='chasse'?2:3));
  PH2.auraTic-=dt;
  if(PH2.auraK>0.5&&P.etat!=='aterre'&&hyp(P.x-TP.gx,P.y-TP.gy)<TP.aura&&PH2.auraTic<=0){PH2.auraTic=0.5;blesserP(Math.round(P2P.aura*0.5),{nom:'aura',sx:TP.gx,sy:TP.gy-2});}
  /* la console : il s'y tient, elle s'ouvre */
  const pres=P.etat!=='aterre'&&hyp(P.x-TP.cx,P.y-TP.cy)<TP.cr&&PH2.etat==='chasse';
  if(pres!==PH2.ouvert){PH2.ouvert=pres;if(!pres)PH2.saisie=[];else son('clic');p2Ecrans();}
  majVagueFeu(dt);majOrbes(dt);majDanse(dt);p2Dehors(dt);
  if(PH2.etat==='transfo'){PH2.transT-=dt;if(PH2.transT<=0)debutTiers(PH2.tiers+1);}
  if(ARMD.flash>0)ARMD.flash=Math.max(0,ARMD.flash-dt*6);
}

/* ---------------- la dague et l'embuscade sur le dos de l'armure (quand le code est tapé) ---------------- */
function armureAPortee(R){
  if(PH2.etat!=='frappe'||ARMD.hp<=0)return null;
  const d=hyp(ARMD.x-P.x,ARMD.y-P.y)-ARMD.r;return d<R?ARMD:null;
}
function cibleDague(marge){
  const g=cibleDague0(marge),a=armureAPortee(REG.dague.portee+(marge||0));
  if(!a)return g;if(!g)return a;
  return hyp(a.x-P.x,a.y-P.y)-a.r<hyp(g.x-P.x,g.y-P.y)-g.r?a:g;
}
function cibleProche(R){
  const g=cibleProche0(R),a=armureAPortee(R);
  if(!a)return g;if(!g)return a;
  return hyp(a.x-P.x,a.y-P.y)-a.r<hyp(g.x-P.x,g.y-P.y)-g.r?a:g;
}
function blesserG(g,dmg,src,opt){
  if(PH2.bonusT>0&&DU_PISTEUR[src])dmg*=2;                        /* (R) l'orbe : sa dague fait deux fois plus de dégâts pendant 20 s */
  if(g===ARMD)return blesserArmure(dmg,src);
  return blesserG0(g,dmg,src,opt);
}

/* ---------------- ce qui se voit en HTML : les trois de devant, la console, son code, la mort ---------------- */
const P2E={dev:$('p2devant'),con:$('p2console'),code:$('p2code'),mort:$('p2mort'),feu:$('p2feu'),btn:$('p2crier')};
function p2Ecrans(){
  if(!P2E.dev)return;
  const jeu=etatJeu==='jeu'&&!PH2.fini;
  /* les trois de devant : leurs symboles, criés (sur une vraie partie, ils les disent à voix haute) */
  const voir=jeu&&PH2.etat==='chasse'&&!PH2.aQuatre;   /* (à quatre : rien, ils le disent à voix haute) */
  P2E.dev.classList.toggle('on',voir);
  if(voir){P2E.dev.innerHTML=HEROS.map((h,i)=>`<div class="hero${PH2.sym?' crie':''}"><span class="tete">${h.e}</span><b>${PH2.sym?PH2.sym[i]:'…'}</b></div>`).join('');}
  /* la console */
  P2E.con.classList.toggle('on',jeu&&PH2.ouvert);
  if(jeu&&PH2.ouvert){
    const cases=HEROS.map((h,i)=>`<i class="case${PH2.saisie[i]?' pleine':''}"><span class="tete">${h.e}</span>${PH2.saisie[i]||''}</i>`).join('');
    P2E.con.querySelector('.cases').innerHTML=cases;
    P2E.con.classList.toggle('attend',!PH2.sym&&!PH2.aQuatre);P2E.con.classList.toggle('erreur',PH2.flashErr>0.3);
  }
  /* son code à lui */
  /* (R, 8 déc.) l'armure cassée : tout s'arrête ; son code reste là ; GO, tous ensemble */
  const amis=jeu&&PH2.etat==='amis'&&!!PH2.code;P2E.code.classList.toggle('on',amis);
  if(amis&&P2E.code.dataset.c!==PH2.code.join('')){P2E.code.dataset.c=PH2.code.join('');
    P2E.code.innerHTML=`<button class="lire" id="p2lire" aria-label="Lire le texte">🔊</button><div class="t1">📣 Crie ton code à tes amis !</div>`+
      `<div class="syms">${PH2.code.map(s=>`<b>${s}</b>`).join('')}</div><div class="t2">Quand ils l'ont tous tapé : « 3, 2, 1… GO ! »</div><button class="jaune" id="p2go">GO !</button>`;}
  if(!amis)P2E.code.dataset.c='';
  /* à terre */
  P2E.mort.classList.toggle('on',jeu&&PH2.mortT>0);
  /* « Pisteur, cache-toi ! » */
  P2E.feu.classList.toggle('on',jeu&&(!!PH2.avert||!!PH2.vg));   /* (le cri reste tant que le feu court) */
  if(P2E.btn)P2E.btn.classList.toggle('on',jeu&&PH2.etat==='chasse'&&!PH2.sym&&P2P.devant===0&&!PH2.aQuatre);
  const md=$('p2mode');if(md)md.textContent=PH2.aQuatre?'👥 À quatre':'🧍 Essai tout seul';
}
(()=>{
  if(!P2E.con)return;
  const T=P2E.con.querySelector('.touches');
  for(const s of SYMS){const b=document.createElement('button');b.textContent=s;b.setAttribute('aria-label','Symbole '+s);
    b.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();initSon();p2Taper(s);});T.appendChild(b);}
  $('p2efface').addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();p2Effacer();});
  for(const el of [P2E.con,P2E.dev,P2E.code])el.addEventListener('pointerdown',e=>e.stopPropagation());
  if(P2E.btn)P2E.btn.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();p2Crier();});
  P2E.code.addEventListener('pointerdown',e=>{const b=e.target.closest('button');if(!b)return;e.preventDefault();initSon();
    if(b.id==='p2go')p2Go();
    else if(b.id==='p2lire'){try{const t=['.t1','.t2'].map(q=>(P2E.code.querySelector(q)||{}).textContent||'').join(' ').replace(/[«»📣]/g,'');speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(t);u.lang='fr-FR';u.rate=0.95;speechSynthesis.speak(u);}catch(_){}}});
  /* le départ : à quatre (on se dit les symboles) ou essai tout seul (un faux devant les crie) */
  const md=$('p2mode');if(md)md.addEventListener('click',e=>{e.preventDefault();PH2.aQuatre=!PH2.aQuatre;try{localStorage.setItem('p2pisteur_aquatre',PH2.aQuatre?'1':'0');}catch(_){}p2Ecrans();});
})();
let p2MortVu=-1;
function p2MajMort(){if(PH2.mortT>0){const n=Math.ceil(PH2.mortT);if(n!==p2MortVu){p2MortVu=n;P2E.mort.querySelector('b').textContent=n;}}}

/* ---------------- dessiné sur le sol et par-dessus (vue.js les appelle) ---------------- */
function p2Sol(){
  /* l'aura de feu autour de Grosbec */
  if(PH2.auraK>0.02){
    const X=fx(TP.gx),Y=fy(TP.gy),R=TP.aura*FT,k=PH2.auraK,b=0.75+0.25*Math.sin(tReel*7);
    const gr=sx.createRadialGradient(X,Y,R*0.2,X,Y,R);gr.addColorStop(0,`rgba(255,120,30,${0.55*k})`);gr.addColorStop(0.75,`rgba(255,70,20,${0.42*k*b})`);gr.addColorStop(1,'rgba(255,40,10,0)');
    sx.fillStyle=gr;sx.beginPath();sx.arc(X,Y,R,0,TAU);sx.fill();
    sx.strokeStyle=`rgba(255,150,60,${0.9*k*b})`;sx.lineWidth=3.2*LW;sx.setLineDash([10*LW,7*LW]);sx.lineDashOffset=-tReel*30;sx.beginPath();sx.arc(X,Y,R*0.98,0,Math.PI);sx.stroke();sx.setLineDash([]);
  }
  /* (la nappe de feu, les abris, la danse des anneaux : dessinés dans le fond peint, src/fond-p2.py et src/rendu-p2.js) */
  /* l'orbe : son ombre au sol (Romain : « on ne sait pas exactement où elle est »), et elle qui tombe */
  const B=PH2.orbe;
  if(B&&!B.porte){const r=(0.5+0.25*(1-Math.min(1,B.z/6)))*FT,c=B.coul==='or'?'255,200,80':'255,70,50';
    sx.fillStyle='rgba(0,0,0,.35)';sx.beginPath();sx.ellipse(fx(B.x),fy(B.y),r,r*0.8,0,0,TAU);sx.fill();
    const p=clamp(B.t/P2P.orbe.vie,0,1);sx.strokeStyle=`rgba(${c},.85)`;sx.lineWidth=2.6*LW;sx.beginPath();sx.arc(fx(B.x),fy(B.y),0.75*FT,-Math.PI/2,-Math.PI/2+TAU*(1-p));sx.stroke();}
  /* la console : un cercle bleu au sol, là où il faut se tenir */
  if(PH2.etat==='chasse'){
    if(PH2.sym||PH2.aQuatre){   /* (le code attend : le cercle bat et des ondes en partent — 6 déc., 17 h 56 : « qu'elle soit mieux indiquée ») */
      const X=fx(TP.cx),Y=fy(TP.cy),R=TP.cr*0.8*FT;sx.fillStyle=`rgba(110,230,255,${0.16+0.1*Math.sin(tReel*5)})`;sx.beginPath();sx.arc(X,Y,R,0,TAU);sx.fill();
      for(let q=0;q<3;q++){const u=(tReel*0.7+q/3)%1;sx.strokeStyle=`rgba(150,240,255,${0.9*(1-u)})`;sx.lineWidth=(3.5-2*u)*LW;sx.beginPath();sx.arc(X,Y,R*(0.6+u*1.6),0,TAU);sx.stroke();}
      sx.strokeStyle='rgba(170,245,255,.95)';sx.lineWidth=3.4*LW;sx.beginPath();sx.arc(X,Y,R,0,TAU);sx.stroke();
      /* et, à ses pieds, des flèches de lumière qui filent vers elle (on ne peut plus la rater) */
      const dx=TP.cx-P.x,dy=TP.cy-P.y,d=hyp(dx,dy);
      if(PH2.sym&&!PH2.ouvert&&!(PH2.mortT>0)&&d>TP.cr+1.2){   /* (en essai seul, quand le faux devant a crié) */const ux=dx/d,uy=dy/d,vx=-uy,vy=ux,w=0.6;sx.lineCap='round';sx.lineJoin='round';
        for(let q=0;q<4;q++){const u=(tReel*1.1+q/4)%1,r=1.0+u*3.2,a=Math.sin(u*Math.PI),cx=P.x+ux*r,cy=P.y+uy*r;
          sx.strokeStyle=`rgba(20,60,80,${0.5*a})`;sx.lineWidth=9*LW;sx.beginPath();sx.moveTo(fx(cx-ux*0.45+vx*w),fy(cy-uy*0.45+vy*w));sx.lineTo(fx(cx),fy(cy));sx.lineTo(fx(cx-ux*0.45-vx*w),fy(cy-uy*0.45-vy*w));sx.stroke();
          sx.strokeStyle=`rgba(160,245,255,${a})`;sx.lineWidth=5*LW;sx.stroke();}
        sx.lineCap='butt';sx.lineJoin='miter';}
    }else{sx.strokeStyle='rgba(110,230,255,.3)';sx.lineWidth=2.6*LW;sx.setLineDash([7*LW,5*LW]);sx.beginPath();sx.arc(fx(TP.cx),fy(TP.cy),TP.cr*0.8*FT,0,TAU);sx.stroke();sx.setLineDash([]);}
  }
  /* les lanternes, quand il porte une orbe : celle de sa couleur l'appelle */
  if(B&&B.porte){const L=B.coul==='or'?TP.lo:TP.lr,c=B.coul==='or'?'255,210,90':'255,80,60',p=(tReel*1.3)%1;sx.strokeStyle=`rgba(${c},${0.9*(1-p)})`;sx.lineWidth=3*LW;sx.beginPath();sx.arc(fx(L[0]),fy(L[1]),(0.7+p*1.2)*FT,0,TAU);sx.stroke();}
}
function p2Air(){
  /* la barre du dos de l'armure (quand on peut la frapper) */
  if(PH2.etat==='frappe'){
    const e=scr(ARMD.x,ARMD.y-0.6,6.0);if(e){const w=150,k=clamp(ARMD.hp/ARMD.max,0,1),X=clamp(e[0],w/2+10,Ws-w/2-10),Y=clamp(e[1],86,Hs-60);
      cx.fillStyle='rgba(0,0,0,.72)';cx.fillRect(X-w/2-2,Y-3,w+4,12);cx.fillStyle='#3a1210';cx.fillRect(X-w/2,Y-1,w,8);
      cx.fillStyle=ARMD.flash>0?'#fff':'#ffb040';cx.fillRect(X-w/2,Y-1,w*k,8);
      cx.font='900 11px Nunito,sans-serif';cx.textAlign='center';cx.textBaseline='bottom';cx.lineWidth=3;cx.strokeStyle='rgba(0,0,0,.8)';cx.strokeText(Math.ceil(ARMD.hp)+' / '+ARMD.max,X,Y-5);cx.fillStyle='#ffe08a';cx.fillText(Math.ceil(ARMD.hp)+' / '+ARMD.max,X,Y-5);
      if(PH2.etat==='frappe')etoiles(X,Y-24,4,22);}
  }
  /* l'orbe qu'il porte : un anneau qui se vide au-dessus de sa tête */
  const B=PH2.orbe;
  if(B&&B.porte){const e=scr(P.x,P.y,3.0);if(e){const p=clamp(B.t/P2P.orbe.vie,0,1);cx.strokeStyle='rgba(0,0,0,.6)';cx.lineWidth=5;cx.beginPath();cx.arc(e[0],e[1],13,0,TAU);cx.stroke();
    cx.strokeStyle=p>0.7?((((tReel*10)|0)%2)?'#fff':'#ff5040'):B.coul==='or'?'#ffd060':'#ff5040';cx.lineWidth=3.4;cx.beginPath();cx.arc(e[0],e[1],13,-Math.PI/2,-Math.PI/2+TAU*(1-p));cx.stroke();}}
}
function p2Interface(L){
  /* le tiers, et ce qui se passe */
  cx.font='800 12px Nunito,sans-serif';cx.textAlign='left';cx.textBaseline='top';
  cx.fillStyle='rgba(241,231,208,.85)';cx.fillText(`Tiers ${PH2.tiers} / 3`,L,32);
  cx.font='900 15px Nunito,sans-serif';cx.fillStyle=P.ombre?'#c8b6ff':nVoient>0?'#ff7a6a':'#9fe6c0';cx.fillText(P.ombre?'◐':nVoient>0?'◉':'○',L+80,30);
  const ic=PH2.etat==='chasse'?'🔥':PH2.etat==='frappe'?'🗡️':PH2.etat==='amis'?'📣':'';
  if(ic){cx.font='15px sans-serif';cx.fillText(ic,L+100,29);}
  /* l'orbe bien rapportée : ×2 et ce qu'il en reste */
  if(PH2.bonusT>0){const x=L+214,y=17,k=PH2.bonusT/P2P.orbe.bonus;cx.fillStyle='rgba(30,22,6,.85)';disque(x,y,12);cx.strokeStyle='#ffd23a';cx.lineWidth=2.4;cx.beginPath();cx.arc(x,y,12,-Math.PI/2,-Math.PI/2+TAU*k);cx.stroke();
    cx.font='900 11px Nunito,sans-serif';cx.textAlign='center';cx.textBaseline='middle';cx.fillStyle='#ffe08a';cx.fillText('×2',x,y+0.5);}
  if(PH2.flashErr>0){cx.globalAlpha=PH2.flashErr*0.35;cx.fillStyle='#ff2a10';cx.fillRect(0,0,Ws,Hs);cx.globalAlpha=1;}
  if(PH2.flashC>0){cx.globalAlpha=PH2.flashC*0.3;cx.fillStyle='#8ff0ff';cx.fillRect(0,0,Ws,Hs);cx.globalAlpha=1;}
  p2MajMort();
}

/* ---------------- la fin, la pause, le pont vers la 3D ---------------- */
function montrerVictoire(){
  etatJeu='fin';boutonsJeu(false);p2Ecrans();
  finCarte.innerHTML=`<h1>Grosbec est tombé !</h1>
  <div class="stats"><span>Durée</span><b>${duree()}</b><span>Golems tombés</span><b>${stats.tues}</b><span>Erreurs de code</span><b>${PH2.stats.erreurs}</b><span>Fois à terre</span><b>${PH2.stats.morts}</b><span>Orbes rapportées</span><b>${PH2.stats.orbes||0}</b><span>Escouades</span><b>${PH2.stats.escouades||0}</b></div>
  <div class="bas"><button class="jaune" id="fRejouer">Rejouer</button></div>`;
  finEl.classList.add('on');$('fRejouer').onclick=()=>demarrer(0,false);
}
(()=>{
  const b=$('p2reg');if(!b)return;
  const CHOIX=[30,60,90,120,180,240,0],nom=v=>v===0?'au bouton 📣':v<60?v+' s':v%60?Math.floor(v/60)+' min '+(v%60):v/60+' min';
  try{const t=localStorage.getItem('p2pisteur_devant');if(t!==null&&CHOIX.includes(+t))P2P.devant=+t;}catch(e){}
  const maj=()=>{b.textContent='Devant : '+nom(P2P.devant);};maj();
  b.onclick=()=>{P2P.devant=CHOIX[(CHOIX.indexOf(P2P.devant)+1)%CHOIX.length];try{localStorage.setItem('p2pisteur_devant',P2P.devant);}catch(e){}maj();p2Ecrans();};
})();
window.P2P_V=P2P.vague;window.P2P=P2P;window.P2P_FEU=FEU?FEU.lumiere:null;window.P2P_FEUJ=FEU;
Object.assign(window.JEU,{horsSalle:(x,y,m)=>horsSalle(x,y,m),abrite:(x,y)=>abrite(x,y),abriD:(x,y)=>abriD(x,y),feuEn:(x,y,t)=>feuEn(x,y,t),PH2});
window.__p2={DEHORS,p2Dehors,p2Go,p2Attendu,p2Go0,PART,feuEn,feuIci,abriDe,abriD,abriG,formeAbri,get ABRIS(){return ABRIS;},p2Abri,pointsAbri,get ABRIP(){return ABRIP;},PH2,P2P,TP,ARMD,p2Crier,p2Taper,p2CodeBon,p2Donne,p2CodeTape,debutTiers,lancerEscouade,escVivantes,abrite,anneauDe,blesserArmure,p2OrbeBoum};
