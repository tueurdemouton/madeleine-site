/* Accueil : le tian provençal se prépare devant six blocs de couleur qui passent derrière lui.
   Le défilement ne fait pas avancer les images une à une (13 par seconde, cela se voyait) : il choisit le bloc et en avance
   une partie, et le reste du plan se joue tout seul, à pleine cadence, comme un film. Remonter la page le rejoue à l'envers.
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

  const N = 240, RAIDEUR = 3.1, AVANCE = 12, GARDE = 26;
  const CALMES = [[0, 15], [127, 145], [198, 239]];   // où les images se ressemblent assez pour un fondu ; ailleurs, il dédoublerait les rondelles
  const scene = section.querySelector('.tian-scene'), toile = section.querySelector('canvas'), c = toile.getContext('2d');
  const blocs = [...section.querySelectorAll('.tian-bloc')], plans = blocs.map((b) => b.dataset.image.split(' ').map(Number));   // « 128 144 » : images calmes, parcourues par le défilement
  const borne = (x, a, b) => Math.min(b, Math.max(a, x));
  const large = matchMedia('(min-width: 64rem)');
  const dossier = Math.min(innerWidth, innerHeight) < 700 && devicePixelRatio * innerWidth < 1300 ? 'p' : 'g';
  const fichiers = new Array(N), decodees = new Map(), enCours = new Set(), perdues = new Set(), arrivees = new Set();
  let H = 0, hauts = [], tailles = [], dessinee = -1, visible = false, tourne = false, commence = false, fini = false;
  let position = 0, vitesse = 0, cible = 0, avant = 0;

  section.classList.add('tian-anime');
  function arreter() { fini = true; section.classList.remove('tian-anime'); tourne = false; visible = false; for (const b of decodees.values()) b.close(); decodees.clear(); }

  // ---------- les images ----------
  /** Images paires : 000 à 119 ; la dernière : 120 ; images intermédiaires : 000b à 118b. */
  const nom = (i) => (i === N - 1 ? '120' : String(i >> 1).padStart(3, '0') + (i % 2 ? 'b' : ''));
  function fichier(i) {
    return fichiers[i] ||= new Promise((ok, non) => { const im = new Image(); im.decoding = 'async'; im.onload = () => { arrivees.add(i); ok(im); if (commence) approvisionner(); }; im.onerror = () => { fichiers[i] = null; non(new Error('image ' + i)); }; im.src = '/images/tian/' + dossier + '/' + nom(i) + '.avif'; });
  }
  async function decoder(i) {
    enCours.add(i);
    try {
      const im = await fichier(i);
      await im.decode();   // hors du fil principal : la page ne se fige pas
      const b = await createImageBitmap(im);
      if (!fini && Math.abs(i - position) <= GARDE * 2) { decodees.set(i, b); demander(); } else b.close();
    } finally { enCours.delete(i); }
  }
  /** La prochaine image à décoder, parmi celles déjà arrivées : ce que la lecture va montrer, dans l'ordre, puis les voisines. */
  function suivante() {
    const manque = (i) => arrivees.has(i) && !decodees.has(i) && !enCours.has(i) && !perdues.has(i);
    const sens = cible >= position ? 1 : -1, pas = Math.max(1, Math.abs(vitesse) / 60);
    for (let k = 0; k <= AVANCE; k++) { const i = Math.round(position + sens * k * pas); if (manque(i)) return i; }
    for (let k = 1; k <= 4; k++) { const i = Math.round(position) - sens * k; if (manque(i)) return i; }
    return -1;
  }
  function approvisionner() {
    for (const [k, b] of decodees) if (Math.abs(k - position) > GARDE && k !== dessinee) { b.close(); decodees.delete(k); }
    while (commence && !fini && enCours.size < 3) {
      const i = suivante();
      if (i < 0) return;
      decoder(i).catch(() => { perdues.add(i); }).then(approvisionner);
    }
  }
  async function charger() {
    if (commence || fini) return;
    commence = true; approvisionner();
    // d'abord une image sur deux, en partant de ce que le visiteur va voir ; les intermédiaires ensuite
    const reste = new Set(Array.from({ length: N }, (_, i) => i));
    const rang = (i) => (i % 2 ? 1000 : 0) + (i >= position - 2 ? i - position : 300 + position - i);
    const file = async () => {
      while (reste.size && !fini) { let i = -1, mieux = Infinity; for (const k of reste) { const x = rang(k); if (x < mieux) { mieux = x; i = k; } } reste.delete(i); await fichier(i).catch(() => { perdues.add(i); }); }
    };
    await Promise.all(Array.from({ length: 16 }, file));   // petits fichiers en HTTP/2 : c'est l'attente qui coûte, pas le poids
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
    const haut = section.getBoundingClientRect().top, seuil = H * .62, dernier = blocs.length - 1;
    let k = 0; hauts.forEach((h, i) => { if (haut + h < seuil) k = i; });
    const part = borne((seuil - haut - hauts[k]) / Math.max(1, k === dernier ? seuil : tailles[k]), 0, 1), [de, a] = plans[k];
    cible = Math.round(de + (a - de) * part);
    blocs.forEach((b, i) => b.classList.toggle('ici', haut + hauts[i] < H * .05 && (i === blocs.length - 1 || haut + hauts[i] + tailles[i] > H * .5)));   // le texte se montre quand le bloc a dépassé le plat, et s'efface avant l'arrivée du légume
  }
  /** Montre la position exacte, entre deux images s'il le faut (fondu des deux voisines) : le plat bouge à chaque
      rafraîchissement de l'écran. Si les images ne sont pas prêtes, la lecture attend ; elle ne saute pas. */
  function dessiner() {
    const a = Math.floor(position + .001), part = a + 1 < N ? position - a : 0, lent = Math.abs(vitesse) < 26 && CALMES.some(([x, y]) => a >= x && a < y);
    if (decodees.has(a) && (part < .04 || decodees.has(a + 1))) return peindre(part < .04 || lent || part < .5 ? a : a + 1, lent && part >= .04 ? part : 0);
    if (dessinee < 0) return;
    const voulue = Math.round(position), sens = voulue > dessinee ? 1 : -1;
    let j = voulue;
    while ((j - dessinee) * sens > 0 && !decodees.has(j)) j -= sens;
    if (Math.abs(voulue - j) > 5) { position = j + sens * 5; vitesse *= .8; }
    if (decodees.has(j)) peindre(j, 0);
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
  function boucle(t) {
    const dt = Math.min(.034, Math.max(.001, (t - avant) / 1000)); avant = t;
    viser();
    // ressort amorti : part vite, se pose en douceur, et garde son élan quand on continue de défiler
    vitesse += (RAIDEUR * RAIDEUR * (cible - position) - 2 * RAIDEUR * vitesse) * dt; position = borne(position + vitesse * dt, 0, N - 1);
    const pose = Math.abs(cible - position) < .06 && Math.abs(vitesse) < 1;
    if (pose) { position = cible; vitesse = 0; }   // au repos : une image nette, jamais un fondu
    dessiner(); approvisionner();
    if (visible && !(pose && peinte === position)) requestAnimationFrame(boucle); else tourne = false;
  }
  function demander() { if (!tourne && visible && !fini) { tourne = true; avant = performance.now(); requestAnimationFrame(boucle); } }

  // ---------- la mise en route ----------
  toile.width = toile.height = dossier === 'g' ? 1000 : 640;
  mesurer(); viser(); position = cible;
  decoder(Math.round(position)).then(dessiner, arreter);   // un navigateur sans AVIF garde la version fixe
  // Safari peut lancer ce script avant d'avoir appliqué la feuille de styles : on remesure à chaque changement de taille
  const taille = new ResizeObserver(() => { mesurer(); demander(); });
  taille.observe(section); taille.observe(scene);
  addEventListener('scroll', () => { charger(); demander(); }, { passive: true });
  if (scrollY > 0) charger();
  new IntersectionObserver((e) => { visible = e[0].isIntersecting; demander(); }).observe(section);
  calme.addEventListener('change', () => { if (calme.matches) arreter(); });
})();
