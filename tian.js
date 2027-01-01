/* Accueil : le tian provençal se prépare devant six blocs de couleur qui passent derrière lui.
   Le défilement ne fait pas avancer les images une à une (13 par seconde, cela se voyait) : il choisit le bloc et en avance
   une partie, et le reste du plan se joue tout seul, à pleine cadence, comme un film. Remonter la page le rejoue à l'envers.
   Règle première : le plat est toujours à l'étape du bloc affiché. Connexion lente, ordinateur chargé, défilement rapide :
   on montre l'image la plus proche déjà prête, on ne fait jamais attendre le plan.
   240 images calculées en 3D (images/tian, fond transparent), dessinées dans un canvas. Rien ne se charge avant que le
   visiteur ne défile, sauf la première image. Seules les images proches du point de lecture restent décodées :
   toutes ensemble, elles prendraient près de 1 Go de mémoire. */
(function () {
  'use strict';
  const section = document.querySelector('.tian');
  if (!section) return;
  const calme = matchMedia('(prefers-reduced-motion: reduce)');
  let figee = false;
  try { figee = localStorage.getItem('madeleine.figee') === '1'; } catch { /* stockage refusé */ }
  if (calme.matches || figee || (navigator.connection && navigator.connection.saveData) || !window.createImageBitmap) return;

  const N = 240, RAIDEUR = 4.4, RETARD = 60, AVANCE = 10, GARDE = 12;
  const CALMES = [[0, 15], [127, 145], [198, 239]];   // où les images se ressemblent assez pour un fondu ; ailleurs, il dédoublerait les rondelles
  const scene = section.querySelector('.tian-scene'), toile = section.querySelector('canvas'), c = toile.getContext('2d');
  const blocs = [...section.querySelectorAll('.tian-bloc')], secours = [[0, 9], [49, 50], [99, 102], [127, 144], [199, 209], [216, 239]];
  // « 127 144 » : images calmes, parcourues par le défilement. Une page gardée en cache peut porter un ancien format : plans de secours.
  const plans = blocs.map((b, k) => { const p = (b.dataset.image || '').split(' ').map(Number); return p.length === 2 && p.every(Number.isFinite) ? p : secours[k]; });
  const borne = (x, a, b) => Math.min(b, Math.max(a, x));
  const large = matchMedia('(min-width: 64rem)');
  const dossier = Math.min(innerWidth, innerHeight) < 700 && devicePixelRatio * innerWidth < 1300 ? 'p' : 'g';
  const fichiers = new Array(N), decodees = new Map(), enCours = new Set(), arrivees = new Set();
  let H = 0, hauts = [], tailles = [], dessinee = -1, visible = false, tourne = false, commence = false, fini = false;
  let position = 0, vitesse = 0, cible = 0, avant = 0;

  section.classList.add('tian-anime');
  function arreter() { fini = true; section.classList.remove('tian-anime'); tourne = false; visible = false; for (const b of decodees.values()) b.close(); decodees.clear(); }

  // ---------- les images ----------
  /** Images paires : 000 à 119 ; la dernière : 120 ; images intermédiaires : 000b à 118b. */
  const nom = (i) => (i === N - 1 ? '120' : String(i >> 1).padStart(3, '0') + (i % 2 ? 'b' : ''));
  function fichier(i) {
    return fichiers[i] ||= new Promise((ok, non) => { const im = new Image(); im.decoding = 'async'; im.onload = () => { arrivees.add(i); ok(im); relancer(); }; im.onerror = () => { fichiers[i] = null; non(new Error('image ' + i)); }; im.src = '/images/tian/' + dossier + '/' + nom(i) + '.avif'; });
  }
  async function decoder(i) {
    enCours.add(i);
    try {
      const im = await fichier(i);
      await im.decode();   // hors du fil principal : la page ne se fige pas
      const b = await createImageBitmap(im);
      if (!fini) { decodees.set(i, b); demander(); } else b.close();
    } finally { enCours.delete(i); }
  }
  /** L'image prête la plus proche d'un point. */
  function proche(dans, i) { for (let d = 0; d < N; d++) { if (dans.has(i - d)) return i - d; if (dans.has(i + d)) return i + d; } return -1; }
  /** Les images utiles maintenant, par ordre d'urgence : celle à montrer, celles qui suivent, quelques-unes derrière, l'arrivée. */
  function utiles() {
    const ici = Math.round(position), sens = cible >= position ? 1 : -1, pas = Math.max(1, Math.abs(vitesse) / 60), liste = new Set([proche(arrivees, ici)]);
    for (let k = 0; k <= AVANCE; k++) liste.add(Math.round(position + sens * k * pas));
    for (let k = 1; k <= 3; k++) liste.add(ici - sens * k);
    liste.add(proche(arrivees, cible));
    return liste;
  }
  /** Libère les images lointaines et décode les utiles. Une image utile n'est jamais libérée : sinon elle serait redécodée sans fin. */
  function approvisionner() {
    if (!commence || fini) return;
    const liste = utiles();
    for (const [k, b] of decodees) if (!liste.has(k) && k !== dessinee && Math.abs(k - position) > GARDE) { b.close(); decodees.delete(k); }
    for (const i of liste) {
      if (enCours.size >= 3) return;
      if (arrivees.has(i) && !decodees.has(i) && !enCours.has(i)) decoder(i).catch(() => { arrivees.delete(i); }).then(relancer);
    }
  }
  /** Toujours dans une nouvelle tâche : dans Safari, des décodages enchaînés sans pause figeraient la page entière. */
  let prevu = false;
  function relancer() { if (!prevu) { prevu = true; setTimeout(() => { prevu = false; approvisionner(); }, 0); } }
  async function charger() {
    if (commence || fini) return;
    commence = true; approvisionner();
    // une image sur douze d'abord, pour que chaque étape ait vite la sienne ; puis une sur quatre, une sur deux, toutes.
    // À chaque tour, on part de ce que le visiteur a sous les yeux. Les intermédiaires attendent une connexion rapide.
    const debut = performance.now(), reste = new Set(Array.from({ length: N }, (_, i) => i));
    const tour = (i) => (i === N - 1 || i % 12 === 0 ? 0 : i % 4 === 0 ? 1 : i % 2 === 0 ? 2 : 3);
    const rang = (i) => tour(i) * 1000 + (i >= position - 2 ? i - position : 300 + position - i);
    const file = async () => {
      while (reste.size && !fini) {
        let i = -1, mieux = Infinity; for (const k of reste) { const x = rang(k); if (x < mieux) { mieux = x; i = k; } }
        if (i < 0 || (i % 2 && i !== N - 1 && performance.now() - debut > 9000)) return;
        reste.delete(i); await fichier(i).catch(() => {});
      }
    };
    await Promise.all(Array.from({ length: 12 }, file));   // petits fichiers en HTTP/2 : c'est l'attente qui coûte, pas le poids
  }

  // ---------- le dessin ----------
  /** Le canvas garde la taille des images ; c'est le CSS qui l'agrandit, sans rien recalculer à chaque image. */
  function mesurer() {
    const L = scene.clientWidth; H = scene.clientHeight;
    let cote, x, y;
    if (large.matches) { const haut = 64; cote = Math.min((H - haut) * 1.06, L * .66, 980); x = Math.min(L * .69, L / 2 + 400) - cote / 2; y = haut + (H - haut - cote) / 2; }
    else { cote = Math.min(L * 1.12, H * .7); x = (L - cote) / 2; y = H * .27 + Math.max(0, H * .68 - cote) / 2; }
    hauts = blocs.map((b) => b.offsetTop); tailles = blocs.map((b) => b.offsetHeight);
    for (const [nomCss, v] of [['--x', x], ['--y', y], ['--cote', cote]]) toile.style.setProperty(nomCss, Math.round(v) + 'px');
  }
  /** Le bloc qui atteint le plat lance son plan. La molette fait avancer les images calmes de ce bloc ; entre deux
      blocs, les gestes rapides (chute, rangement) se jouent toujours d'eux-mêmes. */
  function viser() {
    const haut = section.getBoundingClientRect().top, seuil = H * .68, dernier = blocs.length - 1;
    let k = 0; hauts.forEach((h, i) => { if (haut + h < seuil) k = i; });
    const part = borne((seuil - haut - hauts[k]) / Math.max(1, k === dernier ? seuil : tailles[k]), 0, 1), [de, a] = plans[k];
    cible = Math.round(de + (a - de) * part);
    blocs.forEach((b, i) => b.classList.toggle('ici', haut + hauts[i] < H * .05 && (i === blocs.length - 1 || haut + hauts[i] + tailles[i] > H * .5)));   // le texte se montre quand le bloc a dépassé le plat, et s'efface avant l'arrivée du légume
  }
  /** Montre la position exacte, entre deux images dans les moments calmes (fondu des deux voisines) ; sinon, et toujours
      si elle n'est pas prête, l'image prête la plus proche. */
  function dessiner() {
    const a = Math.floor(position + .001), part = a + 1 < N ? position - a : 0;
    const fondu = part >= .04 && Math.abs(vitesse) < 26 && CALMES.some(([x, y]) => a >= x && a < y);
    if (fondu && decodees.has(a) && decodees.has(a + 1)) return peindre(a, part);
    const j = proche(decodees, Math.round(position));
    if (j >= 0) peindre(j, 0);
  }
  let peinte = -1;
  function peindre(a, part) {
    if (a + part === peinte) return;
    peinte = a + part; dessinee = part > .5 ? a + 1 : a;
    c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1; c.clearRect(0, 0, toile.width, toile.height);
    c.globalAlpha = 1 - part; c.drawImage(decodees.get(a), 0, 0);
    if (part) { c.globalCompositeOperation = 'lighter'; c.globalAlpha = part; c.drawImage(decodees.get(a + 1), 0, 0); }
    section.classList.toggle('tian-fini', dessinee > 224);
  }
  /** Un pas de temps réel, quelle que soit la cadence de l'écran : ressort amorti, qui part vite et se pose en douceur. */
  function avancer(dt) {
    if (Math.abs(cible - position) > RETARD) { position = cible - Math.sign(cible - position) * RETARD; vitesse = 0; }   // étapes déjà dépassées : on n'y revient pas
    const x = position - cible, e = Math.exp(-RAIDEUR * dt), b = vitesse + RAIDEUR * x;
    position = borne(cible + (x + b * dt) * e, 0, N - 1); vitesse = (vitesse - RAIDEUR * b * dt) * e;
  }
  function boucle() {
    tourne = false;
    const t = performance.now(), dt = Math.min(1, Math.max(0, (t - avant) / 1000)); avant = t;
    viser(); avancer(dt);
    const pose = Math.abs(cible - position) < .06 && Math.abs(vitesse) < 1;
    if (pose) { position = cible; vitesse = 0; }   // au repos : une image nette, jamais un fondu
    dessiner(); approvisionner();
    if (!pose) demander(true);
  }
  function demander(suite) { if (tourne || !visible || fini) return; tourne = true; if (suite !== true) avant = Math.max(avant, performance.now() - 20); requestAnimationFrame(boucle); }

  // ---------- la mise en route ----------
  toile.width = toile.height = dossier === 'g' ? 1000 : 640;
  mesurer(); viser(); position = cible;
  decoder(Math.round(position)).then(dessiner, () => { if (!decodees.size) arreter(); });   // un navigateur sans AVIF garde la version fixe
  // Safari peut lancer ce script avant d'avoir appliqué la feuille de styles : on remesure à chaque changement de taille
  const taille = new ResizeObserver(() => { mesurer(); demander(); });
  taille.observe(section); taille.observe(scene);
  addEventListener('scroll', () => { charger(); demander(); }, { passive: true });
  if (scrollY > 0) charger();
  new IntersectionObserver((e) => { visible = e[e.length - 1].isIntersecting; demander(); }).observe(section);
  calme.addEventListener('change', () => { if (calme.matches) arreter(); });
})();
