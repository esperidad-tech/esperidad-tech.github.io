/* Brumeval, le village en surface : le plan, une seule description pour toutes les vues.
   Mesures en mètres. x = est, y = nord, h = hauteur au-dessus de la rivière.
   a = direction de la façade en degrés : 0 = sud, 90 = est, 180 = nord, -90 = ouest. */
var V = (function(){
var RIVIERE = [[118,48],[86,14],[68,-10],[55,-32],[24,-48],[-16,-54],[-56,-62],[-120,-80]];
var PLACE = {x0:-15, x1:15, y0:-10, y1:14, h:8.5};
var PONT = {n:[20.8,-41], s:[27,-54], h:4.2, w:4.6};

/* type : rue (une charrette passe), ruelle (à pied), escalier, chemin (terre) ; max = pente la plus forte permise */
var VOIES = [
 {id:'lanternes-bas', nom:'Rue des Lanternes', type:'rue', w:4.6, max:.125, pts:[[20.8,-41],[23.6,-33],[24,-26],[24,-17.5],[19.6,-8.2],[14,-3]]},
 {id:'lanternes-haut', nom:'Rue des Lanternes', type:'rue', w:4.2, max:.13, pts:[[-13,9.5],[-19.4,18],[-20.1,24],[-20.1,31],[-19.3,37],[-10,44],[1,50],[3,62]]},
 {id:'four', nom:'Rue du Four', type:'ruelle', w:3.4, max:.2, pts:[[-11,-9],[-11,-19],[-11,-28],[-11,-35],[-10,-41]]},
 {id:'brumes', nom:'Ruelle des Brumes', type:'ruelle', w:2.8, max:.14, pts:[[-19.4,18],[-30,16],[-42,16.2],[-54,16.5]]},
 {id:'esc-eglise', nom:'Escalier de l’église', type:'escalier', w:3, max:.4, fin:13.8, pts:[[14.5,11.5],[19.5,14],[18.4,19.5],[16.4,25.3]]},
 {id:'eglise', nom:'Chemin de l’église', type:'chemin', w:2.8, max:.15, pts:[[-10,44],[3,43.4],[14.4,38.5]]},
 {id:'sage', nom:'Sentier du Sage et du puits', type:'chemin', w:2, max:.3, pts:[[-19,35],[-26.5,36],[-31,49],[-49,47]]},
 {id:'quai-ouest', nom:'Chemin de l’eau', type:'chemin', w:2.8, max:.15, pts:[[20.8,-41],[8,-41.5],[-8,-41],[-20,-40],[-32,-41.3],[-43,-43.6],[-50.5,-46]]},
 {id:'cour', nom:'La cour cachée', type:'escalier', w:2.4, max:.36, secret:true, pts:[[6.5,-9.6],[6.8,-20],[5,-27],[3.2,-34],[3,-41.2]]},
 {id:'citerne', nom:'Passage de la citerne', type:'ruelle', w:1.8, max:.3, secret:true, pts:[[-19.3,37],[-9.6,37],[-8.1,31],[-2,29.3],[6,28.8],[11.5,27.4],[16.4,25.3]]},
 {id:'herboriste', nom:'Sentier de l’herboriste', type:'chemin', w:1.6, max:.3, secret:true, pts:[[-28.2,16.2],[-28.2,6],[-28.6,-10],[-26,-28],[-22,-40]]},
 {id:'quai-est', nom:'Chemin du moulin', type:'chemin', w:2.4, max:.15, pts:[[20.8,-41],[33.5,-35.8],[42,-26],[45,-15],[51,-3]]},
 {id:'est', nom:'Route de la vallée', type:'chemin', w:3.6, max:.12, pts:[[27,-54],[33,-64],[48,-70],[72,-70],[100,-66]]}
];

/* cat : jeu (déjà dans les enquêtes), heros, metier (pour vivre en autonomie), maison (ordinaire) */
/* la terrasse du lavoir (Romain, 24 décembre) : plate, au bord de l’eau ; a en radians */
var LAVOIR = {x:4, y:-47, a:.125, h:2.42, lx:7.2, ly:3.5};
var LIEUX = [], DIR = {sud:0, est:90, nord:180, ouest:-90};
function un(id, nom, cat, x, y, a, w, d, note){ LIEUX.push({id:id, nom:nom, cat:cat, x:x, y:y, a:a, w:w, d:d, note:note || ''}); }
/* une rangée de maisons collées : la ligne des façades part de (x, y), chaque maison touche la suivante.
   face = de quel côté regardent les façades ; les maisons s’enchaînent vers le nord (façades est et ouest) ou vers l’est (façades nord et sud) */
function rangee(face, x, y, l){ var a = DIR[face]; l.forEach(function(m){ var w = m[3], d = m[4];
  if(face === 'est' || face === 'ouest'){ un(m[0], m[1], m[2], x + (face === 'est' ? -d/2 : d/2), y + w/2, a, w, d, m[5]); y += w; }
  else { un(m[0], m[1], m[2], x + w/2, y + (face === 'sud' ? d/2 : -d/2), a, w, d, m[5]); x += w; } }); }

/* autour de la place */
rangee('sud', -8, 15, [['mairie','Mairie','jeu',14.5,11,'Le bureau de Grosbec. Dessous : le cachot, puis le laboratoire muré.'], ['cirier','Bougies et lanternes','metier',7.5,8,'Il fabrique les lanternes de la place.']]);
rangee('est', -16, -15, [['boulangerie','Boulangerie','jeu',9,9,'Gaspard, au coin de la rue du Four.'], ['taverne','Taverne','jeu',13,10,'Le Chaudron fêlé, chez Margot, ouvert sur la place.']]);
rangee('nord', -7.5, -11, [['boucherie','Boucherie','metier',8.5,8.5,'Avec son fumoir.'], ['halle','Halle du marché','metier',12.5,8.5,'Ouverte des deux côtés : on la traverse pour trouver la cour cachée.']]);
rangee('ouest', 16.2, 1.8, [['poste','Poste','jeu',8,8,'Victor, le facteur.']]);
/* la rue qui monte du pont */
rangee('ouest', 27, -31, [['ecurie','Écurie','metier',10.5,7.5,'Le cheval et la charrette de Bastien, contre la forge.'], ['forge','Forge','metier',9,7.5,'Collée à l’écurie : on y ferre le cheval.']]);
rangee('est', 21, -31, [['m1','Maison','maison',7,7.5], ['m2','Maison','maison',7,7.5]]);
un('couture', 'Couture', 'jeu', 25.4, -3.6, -60, 7.5, 7.5, 'L’atelier de Mélusine.');
un('m3', 'Maison', 'maison', 11.5, -34.5, 0, 8, 7);
/* la rue du Four */
rangee('ouest', -8.8, -35.5, [['m4','Maison','maison',8,8], ['potier','Potier','metier',8,8,'Vaisselle et tuiles, avec son four, dos à la boucherie.']]);
rangee('est', -13.2, -32, [['m5','Maison','maison',8,8], ['herboristerie','Herboristerie','jeu',9,8.5,'Iris et son carré de lavande.']]);
/* la rue qui monte à la forêt */
rangee('ouest', -17, 20.6, [['odette','Chez Odette','jeu',7.5,7,'Les sept chats, et son voisin juste en face.'], ['m6','Maison','maison',7.5,7]]);
rangee('est', -23, 20.2, [['voisin','Le voisin','jeu',6.5,6.8,'Il voit tout ce qui se passe chez Odette.'], ['tim','Chez Tim','jeu',6.5,6.8,'Le petit ramoneur et son chien Pirate.']]);
rangee('nord', -6, 41, [['ecole','École','metier',11,8.5,'Près de l’église, au calme.']]);
/* la ruelle des Brumes */
rangee('sud', -53, 18.6, [['basile','Chez Basile','jeu',7,6.5,'Le jardinier, juste au-dessus de son potager.'], ['bastien','Chez Bastien','jeu',7,6.5,'Le charretier. Son cheval est à l’écurie, en bas.'], ['silas','Chez Silas','jeu',7,6.5,'Le garde champêtre.']]);
rangee('nord', -37.5, 14, [['barde','Maison du Barde','heros',7.5,7,'Toute simple, à deux pas de la taverne.']]);
/* les hauteurs */
un('eglise', 'Église et clocher', 'jeu', 23, 37, -30, 10, 22, 'Le clocher se voit de partout. Dessous : la crypte et la porte aux quatre signes.');
un('citerne', 'Citerne', 'metier', 9.3, 34.3, 0, 5.2, 5.2, 'Plus haute que la place : l’eau descend toute seule à la fontaine.');
un('sage', 'Maison du Sage', 'heros', -35.5, 39.5, 60, 7.5, 7.5, 'Une petite maison et sa tour, sur sa butte.');
un('pisteur', 'Cabane du Pisteur', 'heros', -5.8, 60, 60, 7.5, 7, 'En lisière : il part de là vers la forêt.');
un('bois', 'Réserve de bois', 'metier', 12, 57, -90, 9, 6.5, 'Le bois et le charbon de bois, en lisière.');
/* au bord de l’eau et de l’autre côté */
un('moulin', 'Moulin', 'jeu', 52.2, -19, -120.6, 11, 9.5, 'La roue dans la rivière, la pièce cachée dessous, le vieux tunnel vers le pont.');
un('scierie', 'Menuiserie et scierie', 'metier', 58.05, -9.1, -120.6, 12, 8.6, 'Collée au moulin : la même eau fait tourner la scie.');
un('alchimiste', 'Maison de l’Alchimiste', 'heros', -28, -48.2, -169, 12.4, 11.8, 'À l’écart, sur la pointe au bord de l’eau.');
un('tannerie', 'Tannerie et cordonnier', 'metier', -52, -52.4, -169, 11, 8, 'Tout en aval : ça sent fort et ça salit l’eau.');
rangee('nord', 32, -74, [['ferme','Ferme','metier',18,9,'Étable, poulailler, laiterie, de l’autre côté du pont.'], ['grange','Grange et grenier','metier',13,10,'Collée à la ferme : le foin et le grain pour l’hiver.']]);

/* sans toit */
var DEHORS = [
 {id:'place', nom:'Place des Lanternes', x:0, y:2, note:'La fontaine, les lampions, la fête. Le seul grand espace ouvert.'},
 {id:'lavoir', nom:'Lavoir', x:4, y:-46.8, note:'En amont de l’Alchimiste et de la tannerie, pour garder l’eau propre.'},
 {id:'pont', nom:'Pont', x:24, y:-47.5, note:'On arrive de la vallée par ici. Le vieux tunnel en part.'},
 {id:'puits', nom:'Puits', x:-52, y:46.5, note:'Sec depuis toujours, à l’écart. L’autre entrée des souterrains.'},
 {id:'potager', nom:'Potager', x:-46, y:6, note:'Les terrasses de Basile, plein sud.'},
 {id:'ble', nom:'Champ de blé', x:0, y:-74, note:'Et son épouvantail.'},
 {id:'cimetiere', nom:'Cimetière', x:36, y:44, note:'Contre l’église.'},
 {id:'chene', nom:'Vers le Vieux Chêne', x:4, y:74, note:'La forêt, le carrefour, la clairière.'}
];

function S(a, b, x){ x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x*x*(3 - 2*x); }
function G(x, y, cx, cy, r){ return Math.exp(-((x-cx)*(x-cx) + (y-cy)*(y-cy)) / (2*r*r)); }
/* une ligne souple qui passe par les points, un point tous les `pas` mètres */
function courbe(p, pas){
  var o = [], i, k, n;
  for(i = 0; i < p.length - 1; i++){
    var a = p[Math.max(0,i-1)], b = p[i], c = p[i+1], d = p[Math.min(p.length-1,i+2)];
    n = Math.max(1, Math.round(Math.hypot(c[0]-b[0], c[1]-b[1]) / pas));
    for(k = 0; k < n; k++){ var t = k/n, t2 = t*t, t3 = t2*t;
      o.push([0,1].map(function(j){ return .5*(2*b[j] + (c[j]-a[j])*t + (2*a[j]-5*b[j]+4*c[j]-d[j])*t2 + (3*b[j]-a[j]-3*c[j]+d[j])*t3); })); }
  }
  o.push(p[p.length-1].slice()); return o;
}
var RIV = courbe(RIVIERE, 4);
/* distance au milieu de la rivière (+ au nord, côté village) et où l'on est le long de l'eau (0 = amont, 1 = aval) */
function riv(x, y){
  var m = 1e9, s = 1, t = 0, i;
  for(i = 0; i < RIV.length - 1; i++){
    var a = RIV[i], b = RIV[i+1], dx = b[0]-a[0], dy = b[1]-a[1], u = Math.max(0, Math.min(1, ((x-a[0])*dx + (y-a[1])*dy) / (dx*dx+dy*dy)));
    var ex = x-a[0]-u*dx, ey = y-a[1]-u*dy, d = ex*ex+ey*ey;
    if(d < m){ m = d; s = dx*(y-a[1]) - dy*(x-a[0]) < 0 ? 1 : -1; t = (i+u) / (RIV.length-1); }
  }
  return {d:Math.sqrt(m)*s, t:t};
}
function eau(t){ return .9 - .9*t; }
/* la colline nue */
function nu(x, y){
  var r = riv(x, y), d = r.d;
  if(d >= 0) return 2.4 + 6.1*S(9,40,d) + 9.5*S(58,122,d) + 5*G(x,y,24,38,13) + 4*G(x,y,-37,41,11) + .4*Math.sin(x/13+1)*Math.sin(y/17)*S(26,60,d);
  return 2.4 + 2.5*S(14,60,-d) + .4*Math.sin(x/15)*Math.sin(y/14)*S(12,30,-d);
}
function dansPlace(x, y, m){ return x > PLACE.x0-m && x < PLACE.x1+m && y > PLACE.y0-m && y < PLACE.y1+m; }

/* le profil de chaque voie : elle part et arrive à la bonne hauteur, sans dépasser sa pente permise */
var PTS = [];   /* tous les points de toutes les voies : [x, y, h, largeur/2] */
function hVoie(x, y, r){ var m = r*r, h = null; PTS.forEach(function(p){ var d = (p[0]-x)*(p[0]-x) + (p[1]-y)*(p[1]-y); if(d < m){ m = d; h = p[2]; } }); return h; }
VOIES.forEach(function(v){
  var c = courbe(v.pts, 1), n = c.length, i, k;
  function bout(p){
    if(dansPlace(p[0], p[1], 1.5)) return PLACE.h;
    if(Math.hypot(p[0]-PONT.n[0], p[1]-PONT.n[1]) < 2 || Math.hypot(p[0]-PONT.s[0], p[1]-PONT.s[1]) < 2) return PONT.h;
    var h = hVoie(p[0], p[1], 3); return h == null ? nu(p[0], p[1]) : h;
  }
  var h = c.map(function(p){ return dansPlace(p[0], p[1], 0) ? PLACE.h : nu(p[0], p[1]); }), g;
  for(k = 0; k < 60; k++){ g = h.slice(); for(i = 1; i < n-1; i++) h[i] = (g[i-1] + g[i] + g[i+1]) / 3; }
  h[0] = bout(c[0]); h[n-1] = v.fin || bout(c[n-1]);
  var Ls = c.map(function(p, j){ return j ? Math.hypot(p[0]-c[j-1][0], p[1]-c[j-1][1]) : 0; }), bouge = true;
  for(k = 0; k < 40000 && bouge; k++) for(bouge = false, i = 1; i < n; i++){
    var L = Ls[i], e = h[i]-h[i-1], x = Math.abs(e) - v.max*.97*L;
    if(x > .0005){ bouge = true; var q = x*(e > 0 ? 1 : -1), A = i-1 === 0, B = i === n-1; if(A && B) break; if(A) h[i] -= q; else if(B) h[i-1] += q; else { h[i] -= q/2; h[i-1] += q/2; } }
  }
  v.c = c.map(function(p, j){ return [p[0], p[1], h[j]]; });
  v.long = 0; v.pente = 0;
  for(i = 1; i < n; i++){ var l = Math.hypot(c[i][0]-c[i-1][0], c[i][1]-c[i-1][1]); v.long += l; v.pente = Math.max(v.pente, Math.abs(h[i]-h[i-1])/l); }
  v.c.forEach(function(p){ PTS.push([p[0], p[1], p[2], v.id === 'cour' && p[1] < -21.4 && p[1] > -37 ? 4.9 : v.w/2]); });   /* la cour cachée est plate d'un mur à l'autre */
});

/* chaque bâtiment est posé à plat, à la hauteur de sa rue */
LIEUX.forEach(function(b){
  var r = b.a*Math.PI/180; b.f = [Math.sin(r), -Math.cos(r)]; b.u = [Math.cos(r), Math.sin(r)];
  var px = b.x + b.f[0]*b.d/2, py = b.y + b.f[1]*b.d/2, h = dansPlace(px, py, 4) ? PLACE.h : hVoie(px, py, 11);
  var n = nu(b.x, b.y); b.h = h == null ? n : Math.max(h - .5, Math.min(h + .9, n));
  if(b.id === 'eglise') b.h = 14.4; if(b.id === 'scierie') b.h = LIEUX.filter(function(m){ return m.id === 'moulin'; })[0].h;
});
function rect(b, x, y){ var X = x-b.x, Y = y-b.y, u = Math.abs(X*b.u[0]+Y*b.u[1])-b.w/2, v = Math.abs(X*b.f[0]+Y*b.f[1])-b.d/2; return Math.hypot(Math.max(u,0), Math.max(v,0)); }

/* le sol fini : la colline, les terrasses des maisons, la place, puis les rues, puis la rivière */
function sol(x, y){
  var r = riv(x, y), h = nu(x, y), i, w = 0, s = 0, m = 0, k;
  for(i = 0; i < LIEUX.length; i++){ var b = LIEUX[i]; if(Math.abs(b.x-x) > 24 || Math.abs(b.y-y) > 24) continue;
    k = 1 - S(.5, 3.2, rect(b, x, y)); if(k > 0){ var k2 = k*k; w += k2; s += k2*b.h; m = Math.max(m, k); } }
  if(w > 0) h += (s/w - h)*m;
  var dp = Math.hypot(Math.max(PLACE.x0-x, x-PLACE.x1, 0), Math.max(PLACE.y0-y, y-PLACE.y1, 0)); k = 1 - S(.4, 2.6, dp); h += (PLACE.h - h)*k;
  w = s = m = 0;
  for(i = 0; i < PTS.length; i++){ var p = PTS[i], dx = p[0]-x, dy = p[1]-y; if(dx > 8 || dx < -8 || dy > 8 || dy < -8) continue;
    var d = Math.sqrt(dx*dx+dy*dy) - p[3]; k = 1 - S(.2, 2.6, d); if(k > 0){ var q = 1/(.3 + Math.max(0,d+p[3])*Math.max(0,d+p[3])); w += q; s += q*p[2]; m = Math.max(m, k); } }
  if(w > 0) h += (s/w - h)*m;
  /* le lavoir : le sol est plat tout autour, et s’efface sous les dalles et les bassins */
  { var lX = x-LAVOIR.x, lY = y-LAVOIR.y, lu = lX*Math.cos(LAVOIR.a)+lY*Math.sin(LAVOIR.a), lv = -lX*Math.sin(LAVOIR.a)+lY*Math.cos(LAVOIR.a), au = Math.abs(lu)-LAVOIR.lx, av = lv-LAVOIR.ly;
    if(lv > -LAVOIR.ly+.6 && au < 5 && av < 5){ k = 1 - S(.2, 3.2, Math.hypot(Math.max(au, 0), Math.max(av, 0))); k *= S(-LAVOIR.ly+.6, -LAVOIR.ly+2.2, lv); h += (LAVOIR.h-.03 - h)*k; }
    if(au < -.75 && av < -.75 && lv > -LAVOIR.ly+.6) h = Math.min(h, .9); }
  /* la forge est grande ouverte sur la rue : le sol vient au ras de son dallage (Romain, 24 décembre) */
  for(i = 0; i < LIEUX.length; i++) if(LIEUX[i].id === 'forge'){ var g = LIEUX[i], X = x-g.x, Y = y-g.y, gu = Math.abs(X*g.u[0]+Y*g.u[1])-(g.w/2+.1), gv = X*g.f[0]+Y*g.f[1]-g.d/2, gd = Math.hypot(Math.max(gu, 0), gv < 0 ? 0 : Math.max(gv-1.25, 0)); if(gv > -1.5){ k = 1 - S(0, 2.7, gd); h += (g.h-.09 - h)*k; } }
  var ad = Math.abs(r.d), lit = eau(r.t) - 1.3; if(ad < 7) h = lit + (h - lit)*S(3.2, 6.4, ad);
  return h;
}
return {LAVOIR:LAVOIR, RIVIERE:RIVIERE, RIV:RIV, PLACE:PLACE, PONT:PONT, VOIES:VOIES, LIEUX:LIEUX, DEHORS:DEHORS, S:S, courbe:courbe, riv:riv, eau:eau, nu:nu, sol:sol, rect:rect, dansPlace:dansPlace, hVoie:hVoie};
})();
if(typeof module !== 'undefined') module.exports = V;
