# Les retouches du fond peint pour la phase 2 du Pisteur (construire.py les applique au moteur recopié, build/main-temple.js ;
# le moteur de l'essai, essai-3d/src/main.js, n'est pas modifié).
# Romain, 6 décembre, 17 h 56 : « les effets des lampes, des lumières, des braseros… pas très bien faits : des effets plus naturels » ;
# « la nappe de feu… beaucoup plus jolie, comme dans la phase 2 de l'autre côté » ; « la danse… les mêmes effets que la phase 2 des autres ».
#  1. les lumières : plus de taches de couleur ajoutées ; la lumière peinte VIT (elle vacille autour des braseros, respire autour des lampes,
#     du cristal, d'Elyra) et les flammes peintes ondulent ;
#  2. la nappe de feu : la vidéo Higgsfield du feu sur CE temple (salle/feu/), recalée au pixel, montrée seulement là où elle change le sol,
#     coupée derrière les abris (un bord de flammes vivant, de la couleur et de la matière du feu) ; avant, leur bord rougeoie comme une braise ;
#  3. la danse des anneaux : l'énergie rouge et dorée qui court dans le sol, comme la danse de l'autre phase 2.

import json as _json, os as _os
_F = _json.load(open(_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'salle', 'site', 'feu', 'feu.json')))
RIDEAU = '      float p2onde(float x, float s){ return ' + (' + '.join('%.3f * sin(%.6f * x + %.3f + %.3f * s)' % (A, 6.283185 / L, ph, v) for A, L, ph, v in _F['rideau']['ondes']) if 'rideau' in _F else '0.0') + '; }\n'   # (8 déc., 11 h 27 : plus de rideau — la vidéo telle quelle)

def appliquer(mj, rep):
    # --- les nouvelles entrées du fond ---
    mj = rep(mj, "anim: { value: anim }, cr: { value: CRv }, crc: { value: CRc }, fl: { value: FLv } },",
             "anim: { value: anim }, cr: { value: CRv }, crc: { value: CRc }, fl: { value: FLv },\n"
             "      p2c: { value: new THREE.Vector3(SJ.cx, SJ.xoff, SJ.dmax) }, p2vid: { value: P2VIDE }, p2ref: { value: P2VIDE }, p2abri: { value: P2VIDE },\n"
             "      p2v: { value: new THREE.Vector4(0, 0, 0, 0) }, p2an: { value: new THREE.Vector4(0, 0, 0, 0) }, p2anB: { value: new THREE.Vector4(0, 0, 0, 5) }, p2box: { value: new THREE.Vector4(-2, 0, 36, 23) }, p2rid: { value: new THREE.Vector4(-1e4, 0, 26, 0) } },")
    mj = rep(mj, "  const P0 = SJ.portes[0], P1 = SJ.portes[1];",
             "  const P2VIDE = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); P2VIDE.needsUpdate = true;\n  const P0 = SJ.portes[0], P1 = SJ.portes[1];")
    mj = rep(mj, "uniform sampler2D anim; uniform vec4 cr[6]; uniform vec3 crc[6]; uniform vec4 fl[4]; varying vec2 vU;\n      void main(){",
             "uniform sampler2D anim; uniform vec4 cr[6]; uniform vec3 crc[6]; uniform vec4 fl[4]; varying vec2 vU;\n"
             "      uniform vec3 p2c; uniform sampler2D p2vid; uniform sampler2D p2ref; uniform sampler2D p2abri; uniform vec4 p2v; uniform vec4 p2an; uniform vec4 p2anB; uniform vec4 p2box; uniform vec4 p2rid;\n"
             "      vec3 p2lin(vec3 c){ return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c)); }\n"
             "      float p2h(vec2 q){ return fract(sin(dot(q, vec2(127.1, 311.7))) * 43758.5453); }\n"
             "      float p2n(vec2 q){ vec2 i = floor(q), f = fract(q); f = f * f * (3.0 - 2.0 * f); return mix(mix(p2h(i), p2h(i + vec2(1.0, 0.0)), f.x), mix(p2h(i + vec2(0.0, 1.0)), p2h(i + vec2(1.0, 1.0)), f.x), f.y); }\n"
             + RIDEAU +
             "      void main(){")
    # --- 1. les lumières naturelles ---
    a = """        for (int i = 0; i < 6; i++) {
          vec2 d = (p - cr[i].xy) / cr[i].z; float g = exp(-dot(d, d) * 1.2);
          c += crc[i] * g * (0.07 + 0.07 * sin(temps * 1.5 + cr[i].w));
        }"""
    b = """        // (6 déc., phase 2 du Pisteur : la lumière peinte respire — elle se multiplie, elle ne s'ajoute plus en tache)
        for (int i = 0; i < 6; i++) {
          vec2 d = (p - cr[i].xy) / cr[i].z; float g = exp(-dot(d, d) * 1.2);
          float r = 0.5 + 0.5 * sin(temps * 1.1 + cr[i].w) * (0.7 + 0.3 * sin(temps * 2.3 + cr[i].w * 2.0));
          c *= 1.0 + crc[i] * g * (0.05 + 0.12 * r);
        }"""
    mj = rep(mj, a, b)
    a = """        for (int i = 0; i < 4; i++) {
          vec2 d = (p - fl[i].xy) / (fl[i].z * vec2(2.6, 3.0)); float g = exp(-dot(d, d));
          c += vec3(1.0, 0.5, 0.16) * g * (0.08 + 0.025 * sin(temps * 1.3 + fl[i].w));
        }"""
    b = """        // (le feu : la lumière peinte autour de chaque brasero vacille, comme un vrai feu ; la flamme peinte ondule)
        for (int i = 0; i < 4; i++) {
          vec2 d = (p - fl[i].xy - vec2(0.0, fl[i].z * 1.6)) / (fl[i].z * vec2(6.5, 4.2)); float g = exp(-dot(d, d));
          float fk = 0.5 * sin(temps * 7.3 + fl[i].w * 3.0) + 0.3 * sin(temps * 12.7 + fl[i].w * 5.0) + 0.2 * sin(temps * 21.1 + fl[i].w);
          c *= 1.0 + vec3(0.11, 0.07, 0.025) * g * fk;
        }
        if (an.r > 0.02) {
          vec2 w = vec2(sin(p.y * 0.23 + temps * 8.5) * 1.7 + sin(p.y * 0.07 - temps * 5.0) * 1.1, -1.2 - 1.4 * (0.5 + 0.5 * sin(p.x * 0.19 + temps * 6.4)));
          vec3 f2 = texture2D(fond, vec2(clamp((p.x + w.x) / img.x, 0.0005, 0.9995), 1.0 - clamp((p.y + w.y) / img.y, 0.0005, 0.9995))).rgb;
          c = mix(c, f2 * (1.0 + 0.16 * sin(temps * 10.0 + p.y * 0.06) + 0.08 * sin(temps * 23.0)), an.r);
        }"""
    mj = rep(mj, a, b)
    # --- 2 et 3. la nappe de feu, les abris, la danse : sur le sol (avant le bord de la peinture) ---
    a = "        float hors = smoothstep(img.y - 80.0, img.y + 4.0, p.y) + smoothstep(-6.0, -150.0, p.x)"
    b = """        {
          vec4 pq = texture2D(prof, vec2(uv.x, 1.0 - uv.y)); float vq = floor(pq.r * 255.0 + 0.5) * 256.0 + floor(pq.g * 255.0 + 0.5);
          bool sol = vq < 0.5 && pq.b > 0.5 && p.y > sc.z + 1.0;
          float Dq = sc.x * sc.y / max(p.y - sc.z, 1.0); vec2 gq = vec2((p.x - p2c.x) * Dq / sc.y + p2c.y, p2c.z - Dq);   // (le point du sol, en pas de la salle)
          // l'abri (8 déc., 12 h 57, Romain : « des zones comme en triangle, comme dans la phase 2 des autres derrière les cristaux, beaucoup plus
          // petites ») : sa : la distance à son bord, lue dans la carte des abris (0,5 : le bord) ; de : le bord dessiné, un peu en dedans des règles
          // (on n'y croit jamais à tort), qui ondule comme une flamme — le même mouvement que le bord des abris de ceux de devant
          float sa = sol ? texture2D(p2abri, (gq - p2box.xy) / p2box.zw).r : 0.0;
          float vit = 0.5 * p2n(gq * 2.3 + vec2(temps * 0.9, -temps * 1.7)) + 0.35 * p2n(gq * 5.1 - vec2(temps * 2.2, temps * 0.6)) + 0.15 * p2n(gq * 11.0 + temps * 3.1);
          float de = (0.5 - sa) * 0.8 + 0.06 + (vit - 0.5) * 0.17;
          // avant la vague (8 déc., 12 h 57 : plus de bleu) : le marbre de l'abri se réchauffe un peu, et son bord rougeoie comme une braise qui bat
          if (p2v.y > 0.001 && sol) {
            float bat = 0.55 + 0.45 * sin(temps * 6.0), dd0 = 1.0 - smoothstep(-0.03, 0.03, de);
            c = mix(c, c * vec3(1.2, 1.04, 0.82), dd0 * p2v.y * 0.8);
            c += vec3(1.0, 0.42, 0.1) * (exp(-pow((de + 0.03) / 0.07, 2.0)) * 0.9 + dd0 * exp(de / 0.3) * 0.12) * p2v.y * bat * (0.6 + 0.4 * vit);
          }
          // la nappe de feu : la vidéo, là où elle change le sol ; derrière les abris, le marbre reste, bordé de flammes vivantes ;
          // ailleurs (les murs, les colonnes…), la peinture prend la lumière du feu (le rapport entre la vidéo et sa première image) ;
          // le cristal, Raban et Elyra (an.b) gardent leur peinture et rougissent seulement
          if (p2v.x > 0.001) {
            vec2 vu = vec2(clamp(p.x / img.x, 0.0, 1.0), 1.0 - clamp(p.y / img.y, 0.0, 1.0));
            vec3 vb = texture2D(p2vid, vu).rgb, rb = texture2D(p2ref, vu).rgb, dd = abs(vb - rb);
            vec3 vf = p2lin(vb); const vec3 LU = vec3(0.2126, 0.7152, 0.0722);
            // le rideau : le feu s'efface du haut de l'image vers le bas, sous une courbe biscornue (en pixels de la vidéo : la peinture à moitié de taille)
            vec2 ph = p * 0.5; float yr = p2rid.x + p2onde(ph.x, p2rid.y), wr = p2rid.w > 0.5 ? smoothstep(yr - p2rid.z, yr + p2rid.z, ph.y) : 1.0;
            // (la lumière du feu : le rapport de clarté entre la vidéo et sa première image, teinté de feu — jamais par couleur :
            //  sinon les colonnes verdissaient)
            float lr = clamp((dot(vf, LU) + 0.02) / (dot(p2lin(rb), LU) + 0.02), 0.8, 2.6);
            vec3 g3 = lr >= 1.0 ? vec3(1.0) + (lr - 1.0) * vec3(1.15, 0.6, 0.26) : vec3(lr);
            if (sol) {
              float m = smoothstep(0.05, 0.16, max(dd.r, max(dd.g, dd.b)));
              // dans l'abri, le marbre reste (la lumière du feu tout autour) ; dehors, la vidéo de la lave, telle quelle
              float dans = smoothstep(-0.025, 0.025, de);   // (1 : dehors, le feu ; 0 : dans l'abri)
              c *= mix(vec3(1.0), g3, p2v.x * 0.7 * (1.0 - dans) * wr);
              c += c * vec3(0.7, 0.28, 0.08) * m * (1.0 - dans) * p2v.x * 0.35 * wr;   // (le sol de l'abri, éclairé par le feu tout autour)
              c = mix(c, vf, m * dans * p2v.x * wr);
              // le bord de l'abri (8 déc., 12 h 57, Romain : « la délimitation en bleu, ça ne va pas du tout ; le feu, tu le fais de la couleur du feu,
              // avec la même texture que le feu ») : la lave de la vidéo elle-même, plus vive, lèche le bord en langues de flamme qui vacillent (jusqu'à
              // 0,2 pas dedans) ; un cœur clair, fin, sur le bord ; le marbre rougit près du bord. Seulement là où la lave est passée (m)
              float e = clamp(-de / 0.2, 0.0, 1.0), tg = p2n(gq * 6.5 + vec2(temps * 0.8, -temps * 3.3)), tg2 = p2n(gq * 13.0 - vec2(temps * 1.9, temps * 4.6));
              float lang = (1.0 - smoothstep(0.0, 0.25 + 0.6 * tg * (0.6 + 0.4 * tg2), e)) * (1.0 - dans) * m * p2v.x * wr;
              float fk = 0.78 + 0.22 * sin(temps * 13.0 + p.x * 0.031) * sin(temps * 7.3 - p.y * 0.027);
              c = mix(c, vf * (1.3 + 0.4 * tg2) + vec3(0.18, 0.06, 0.0), clamp(lang * 1.15, 0.0, 1.0));
              c += c * vec3(0.55, 0.2, 0.04) * exp(de / 0.3) * (1.0 - dans) * m * p2v.x * wr * 0.6;
              c += vec3(1.0, 0.62, 0.25) * exp(-abs(de + 0.01) * 30.0) * m * p2v.x * wr * fk * 0.3;
            } else {
              c *= mix(vec3(1.0), g3, p2v.x * (1.0 - an.b) * wr);
              c *= 1.0 + vec3(0.55, 0.22, 0.05) * p2v.w * an.b * wr;
            }
          }
          // la danse des anneaux : la place en arcs autour de lui ; tous brûlent d'énergie, sauf un (comme la danse de l'autre phase 2)
          if ((p2anB.y + p2anB.z) > 0.001 && sol && gq.y > p2an.y) {
            float q = (length(gq - p2an.xy) - p2an.z) / p2an.w, nA = p2anB.w, k = clamp(floor(q), 0.0, nA - 1.0), f = q - k;
            if (k > nA - 1.5) f = min(f, 0.5); if (q < 0.0) f = 0.5;
            float vv = p2n(gq * 2.6 + vec2(temps * 0.5, -temps * 1.1)), fin3 = p2n(gq * 7.0 - temps * 0.8);
            vec3 en = mix(vec3(1.0, 0.2, 0.05), vec3(1.0, 0.78, 0.28), vv);
            float danger = step(0.5, abs(k - p2anB.x)), dedans = smoothstep(0.0, 0.07, f) * (1.0 - smoothstep(0.93, 1.0, f));
            float v1 = 1.0 - abs(2.0 * p2n(gq * 1.25 + vec2(3.7, temps * 0.22)) - 1.0), v2 = 1.0 - abs(2.0 * p2n(gq * 3.3 - vec2(temps * 0.18, 1.9)) - 1.0);
            float veines = v1 * v1 * v1 * v1 * v1 * 1.5 + v2 * v2 * v2 * v2 * v2 * v2 * 0.8;
            float dz = max(p2anB.y, p2anB.z), bat2 = 0.65 + 0.35 * sin(temps * 6.0);
            c = mix(c, c * vec3(0.8, 0.62, 0.58), danger * dedans * p2anB.y * 0.55);
            c += en * danger * dedans * (p2anB.y * (0.035 + veines * (0.35 + 0.9 * p2anB.y)) + p2anB.z * (0.45 + 1.0 * veines)) * (0.85 + 0.3 * fin3);
            // (l'anneau sûr : bleu, comme les abris de la nappe de feu — l'autre phase 2 le cerne de bleu aussi)
            c = mix(c, c * vec3(0.62, 0.86, 1.38) + vec3(0.0, 0.025, 0.07), (1.0 - danger) * dedans * dz * 0.85);
            c += vec3(0.3, 0.68, 1.0) * (1.0 - danger) * (exp(-f * f / 0.003) + exp(-(1.0 - f) * (1.0 - f) / 0.003)) * 0.75 * dz * bat2;
          }
        }
""" + a
    mj = rep(mj, a, b)
    # --- les flammes redessinées par-dessus le Pisteur : elles ondulent comme dans le fond ---
    mj = rep(mj, "uniforms: { fond: fondMat.uniforms.fond, anim: fondMat.uniforms.anim, fen: fondMat.uniforms.fen, img: fondMat.uniforms.img },",
             "uniforms: { fond: fondMat.uniforms.fond, anim: fondMat.uniforms.anim, fen: fondMat.uniforms.fen, img: fondMat.uniforms.img, temps: fondMat.uniforms.temps },")
    mj = rep(mj, "    fragmentShader: `uniform sampler2D fond; uniform sampler2D anim; uniform vec2 img; varying vec2 vP;",
             "    fragmentShader: `uniform sampler2D fond; uniform sampler2D anim; uniform vec2 img; uniform float temps; varying vec2 vP;")
    mj = rep(mj, "        gl_FragColor = vec4(texture2D(fond, vec2(uv.x, 1.0 - uv.y)).rgb * 0.99 + vec3(0.03, 0.01, 0.0), a * 0.78);",
             "        vec2 w = vec2(sin(vP.y * 0.23 + temps * 8.5) * 1.7 + sin(vP.y * 0.07 - temps * 5.0) * 1.1, -1.2 - 1.4 * (0.5 + 0.5 * sin(vP.x * 0.19 + temps * 6.4)));\n"
             "        vec3 f2 = texture2D(fond, vec2(clamp((vP.x + w.x) / img.x, 0.0005, 0.9995), 1.0 - clamp((vP.y + w.y) / img.y, 0.0005, 0.9995))).rgb;\n"
             "        gl_FragColor = vec4(f2 * (1.0 + 0.16 * sin(temps * 10.0 + vP.y * 0.06) + 0.08 * sin(temps * 23.0)), a * 0.78);")
    # --- les particules : des braises au-dessus des braseros ; les lueurs choisissent leur nombre (salle.json : part) ---
    mj = rep(mj, "for (const L of SJ.flammes) for (let i = 0; i < 9; i++) src.push({ x: L.x, y: L.y, z: L.z + 0.1, l: 0.35, vz: 1.4, vie: 0.9, coul: new THREE.Color(1, 0.55 + Math.random() * 0.25, 0.15), taille: 1 });",
             "for (const L of SJ.flammes) for (let i = 0; i < 6; i++) src.push({ x: L.x, y: L.y, z: L.z + 0.25, l: 0.3, vz: 1.9, vie: 0.75, coul: new THREE.Color(1, 0.32 + Math.random() * 0.3, 0.04), taille: 1 });")
    mj = rep(mj, "{ const fort = C.larg > 0.5; for (let i = 0; i < (fort ? 14 : 6); i++)", "{ const fort = C.larg > 0.5; for (let i = 0; i < (C.part ?? (fort ? 14 : 6)); i++)")
    return mj
