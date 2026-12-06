// VERSION 33 du combat du Sage (6 décembre) — LES TEXTES COURTS DES CARTES.
// Romain (6 déc., 10 h 01) : « Essaie de réduire au maximum que tu peux, vraiment au maximum, le texte des cartes. Parce qu'on doit
// pouvoir lire vite. »
// Ce sont les textes de la fenêtre des trois cartes (une page du grimoire). Le nom et l'image de la carte disent déjà de quoi on parle :
// le texte ne garde que ce que la carte FAIT, et le chiffre qui change avec le niveau. Les règles ne changent pas ; leurs textes longs
// (G.CARDS[id].txt, dans les règles) servent toujours pour le détail d'un pouvoir (la marge de la tablette, le message quand on touche
// un pouvoir sur téléphone) et pour l'aide-mémoire.
// Pour une rune nouvelle, le premier niveau dit comment la tracer ; les niveaux suivants ne le répètent pas.
// Une carte = la liste de ses textes, niveau par niveau. `node v33/verifier-textes.js` vérifie que chaque carte y est, avec le bon nombre
// de niveaux, et que chaque chiffre d'un texte court est bien dans le texte long des règles.
const COURT = (() => {
  const n = (f, ...v) => v.map(f);
  return {
    // le bâton
    rapide: ['Le bâton tire plus vite.', 'Le bâton tire encore plus vite.', 'Le bâton tire 2 fois plus vite.'],
    // les runes
    encrier: n(x => `${x} d’encre max. Plein tout de suite.`, 14, 16, 18),
    brulant: n(x => `Le trait laisse du feu ${x} s.`, 2, 3, 4),
    epines: n(x => `Le mur blesse : ${x} par seconde.`, 1, 2, 3),
    tonnerre: n(x => `Le V sonne les golems ${x} s.`, '1,5', '2,5', '3,5'),
    chaine: n(x => `Le trait lance un éclair sur ${x} golems.`, 3, 5, 7),
    solide: n(x => `Le mur dure ${x} s.`, 4, 5, 6),
    large: ['Trait plus large.', 'Trait encore plus large.', 'Trait très large.'],
    grandv: ['V 1,5 fois plus grand.', 'V 2 fois plus grand.', 'V sans limite.'],
    long: ['Trait jusqu’à la moitié de la salle.', 'Trait à travers toute la salle.'],
    plume: n(x => `Changer de rune en moins de ${x} s : −1 encre.`, 3, 4, 5),
    trace: n(x => `Le trait laisse une trace ${x} s : elle ralentit.`, 4, 6, 8),
    mine: n(x => `Les traces sonnent ${x} s.`, 1, '1,5', 2),
    pure: n(x => `Encrier plein : trait géant, ${x} dégâts.`, 4, 5, 6),
    lasso: n(x => `Le V sonne les gros golems ${x} s.`, 2, 3, 4),
    eblouir: n(x => `Le trait sonne les survivants ${x} s.`, 1, 2, 3),
    // les sorts
    sceau: n(x => `Après une rune : feu autour des amis, ${x} s.`, 3, 4, 5),
    bouclier: n(x => `Chaque ami bloque 1 coup. Revient en ${x} s.`, 20, 15, 10),
    chouette: n(x => `À chaque rune, elle attaque : ${x} dégâts.`, 3, 5, 8),
    mur: ['Trace un arc : un mur de 3 s.'],
    spirale: ['Trace un escargot : repousse tout. Coût : la moitié.'],
    dome: ['Trace un cercle : amis intouchables 2,5 s. Coût : 4.', 'Amis intouchables 4 s.', 'Amis intouchables 5,5 s.'],
    cage: ['Cercle loin des amis : golems enfermés 3 s. Coût : 3.', 'Golems enfermés 4 s.', 'Golems enfermés 5 s.'],
    collier: ['Trait sur un gros golem sonné : il t’aide 6 s.', 'Il t’aide 9 s. 2 à la fois.', 'Il t’aide 12 s. 3 à la fois.'],
    // les cadeaux
    aimant: ['Attire l’encre de plus loin.', 'Attire l’encre de plus loin.', 'Attire l’encre de plus loin.'],
    pas: ['Tu cours plus vite.', 'Tu cours encore plus vite.', 'Tu cours très vite.'],
    moisson: n(x => `Gros golems : +${x} encre.`, 1, 2, 3),
    medit: n(x => `Sans graver ${x} s : l’encre remonte.`, 5, 4, 3),
    soin: ['+5 de protection.'],
    // les builds
    chouettes: ['2 chouettes, avec des éclairs.', '4 chouettes.', 'Elles jettent les golems.'],
    orage: ['Un golem qui éclate : foudre sur 3 autres.', 'La foudre fait éclater les sonnés.', 'Chaque rune : foudre sur 5 golems.'],
    scribe: ['Runes à −1 encre. L’encre remonte seule.', 'Combo ×4 : 6 s d’encre gratuite.', 'Chaque rune part 2 fois. Frénésie dès ×3.'],
    sanctuaire: ['Ton bouclier sonne les golems autour.', 'À la fin, il les projette au loin.', 'Et il fait éclater les sonnés.'],
    miroir: ['Chaque rune est copiée en face.', '3 copies de chaque rune.', '7 copies, tout autour !'],
    volcan: ['Feu 2 fois plus fort, et contagieux.', 'Un golem brûlé explose.', 'Les golems en feu paniquent. Trait de lave.'],
    bowling: ['V à 1 d’encre. Les golems chassés renversent tout.', 'Les renversés deviennent des boulets.', 'Chaque boulet explose.'],
    tornade: ['Escargot à 4 d’encre.', 'L’escargot devient une tornade.', 'Tornade plus longue, qui déchiquette.'],
    rempart: ['Mur : +2 s, et il brûle.', 'Le mur repousse et sonne.', 'À la fin, le mur explose.'],
    prison: ['Les golems en cage sont sonnés.', 'Cage : +2 s, et elle attire.', 'À la fin, la cage explose : 4 dégâts.'],
    calli: ['3 runes différentes de suite : la 3e part 2 fois.', 'Ensuite, chaque rune part 2 fois, gratuite.', '5 de suite : une vague sonne toute la salle.'],
    mines: ['Les traces explosent : 3 dégâts.', 'L’explosion fait éclater les sonnés.', 'Explosions en chaîne, 2 fois par trace.'],
    soleil: ['Le trait géant sonne les survivants.', 'Le trait géant part en croix.', 'Puis une pluie de lumière sur 8 golems.'],
    dompteur: ['Golems domptés : 2 fois plus forts, +4 s.', 'À la fin, ils explosent : 4 dégâts.', 'Dompte aussi les petits, et 2 de plus.'],
  };
})();
if (typeof module !== 'undefined') module.exports = COURT;
