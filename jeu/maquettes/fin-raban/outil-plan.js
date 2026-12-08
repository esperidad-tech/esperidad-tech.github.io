// outil-plan.js : imprime la suite écrite (qui parle, où, quand) à partir de site/index.html, pour vérifier les temps sans navigateur.
const fs = require('fs');
const h = fs.readFileSync(__dirname + '/site/index.html', 'utf8');
const js = h.match(/<script>([\s\S]*)<\/script>/)[1];
const doc = { getElementById: () => ({ classList: { toggle() {}, add() {}, remove() {} }, children: [], querySelectorAll: () => [], appendChild() {}, style: {} }), body: {}, createElement: () => ({ dataset: {}, style: { setProperty() {} }, classList: {} }), documentElement: {} };
const win = {}; const ls = { getItem: () => null, setItem() {} };
new Function('window', 'document', 'localStorage', 'requestAnimationFrame', js)(win, doc, ls, () => {});
const P = win.__fin.PLAN, D = win.__fin.DEPARTS, f = s => (Math.floor(s / 60) + ' min ' + (s % 60).toFixed(1).padStart(4, '0') + ' s');
for (const e of P) if (e.k !== 'son') console.log(f(e.t).padEnd(15), (e.r || '').padEnd(11), e.k.padEnd(9), e.n || e.cadre || (e.i != null ? 'question ' + (e.i + 1) : '') || '');
console.log('\nles questions :', win.__fin.PLAN.questions.map((q, i) => (i + 1) + ' : ' + f(q.debut)).join(' | '));
console.log('le choix à', f(P.choix), '; départs d\'essai :', JSON.stringify(D));
// vérification : sur une même tablette, deux voix ne se chevauchent jamais (réponses de Raban comprises, au pire)
