// alleger-anime.mjs <entrée.json> <sortie.json> <triangles> [erreur, 0.01] : un modèle ANIMÉ du jeu (un fichier .json { glb: … }) ramené à
// peu de triangles pour le téléphone. Les sommets gardés gardent leurs os et leurs poids : les mouvements ne changent pas.
// (5 décembre au soir, Romain, iPhone 16 Pro : « moins de 20 images par seconde ». Un golem fait 60 à 120 points de haut à l'écran :
//  ses 30 000 triangles étaient bien plus petits qu'un point. combat-pisteur-3d/construire.py s'en sert pour tous ses modèles.)
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { weld, simplify, prune } from '@gltf-transform/functions'; import { MeshoptSimplifier } from 'meshoptimizer'; import fs from 'fs';
const [ent, sor, nb, err] = process.argv.slice(2);
const J = JSON.parse(fs.readFileSync(ent, 'utf8')); const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const doc = await io.readBinary(new Uint8Array(Buffer.from(J.glb, 'base64')));
const compte = () => { let t = 0, s = 0; for (const m of doc.getRoot().listMeshes()) for (const p of m.listPrimitives()) { const i = p.getIndices(); t += (i ? i.getCount() : p.getAttribute('POSITION').getCount()) / 3; s += p.getAttribute('POSITION').getCount(); } return [t, s]; };
const [t, s] = compte(); await MeshoptSimplifier.ready;
if (t > +nb * 1.05) await doc.transform(weld(), simplify({ simplifier: MeshoptSimplifier, ratio: +nb / t, error: +(err || 0.01), lockBorder: false }), prune({ keepAttributes: true, keepLeaves: true }));
const [t2, s2] = compte();
J.glb = Buffer.from(await io.writeBinary(doc)).toString('base64'); fs.writeFileSync(sor, JSON.stringify(J));
console.log(ent.split('/').pop(), ':', t, '→', t2, 'triangles ;', s, '→', s2, 'sommets ;', Math.round(fs.statSync(sor).size / 1e3), 'Ko');
