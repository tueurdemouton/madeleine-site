/* Accueil : le tian provençal se prépare au rythme du défilement, devant six blocs de couleur qui passent derrière lui.
   121 images calculées en 3D (images/tian, fond transparent), dessinées dans un canvas. Rien ne se charge avant que le
   visiteur ne défile, sauf la première image. Seules les images proches du point de lecture restent décodées :
   toutes ensemble, elles prendraient près de 500 Mo de mémoire. */
(function () {
  'use strict';
  const section = document.querySelector('.tian');
  if (!section) return;
  const calme = matchMedia('(prefers-reduced-motion: reduce)');
  let figee = false;
  try { figee = localStorage.getItem('madeleine.figee') === '1'; } catch { /* stockage refusé */ }
  if (calme.matches || figee || (navigator.connection && navigator.connection.saveData) || !window.createImageBitmap) return;

  const N = 121, VOISINES = 9, REPERES = 12;
  const scene = section.querySelector('.tian-scene'), toile = section.querySelector('canvas'), c = toile.getContext('2d');
  const blocs = [...section.querySelectorAll('.tian-bloc')], reperes = blocs.map((b) => Number(b.dataset.image));
  const borne = (x) => Math.min(1, Math.max(0, x)), doux = (t) => t * t * (3 - 2 * t);
  const large = matchMedia('(min-width: 64rem)');
  const dossier = Math.min(innerWidth, innerHeight) < 700 && devicePixelRatio * innerWidth < 1300 ? 'p' : 'g';
  const fichiers = new Array(N), decodees = new Map(), enCours = new Set(), perdues = new Set();
  let L = 0, H = 0, milieux = [], hauts = [], dessinee = -1, visible = false, tourne = false, avancement = 0, centre = 0, commence = false, fini = false;

  section.classList.add('tian-anime');
  function arreter() { fini = true; section.classList.remove('tian-anime'); tourne = false; visible = false; for (const b of decodees.values()) b.close(); decodees.clear(); }

  // ---------- les images ----------
  function fichier(i) {
    return fichiers[i] ||= new Promise((ok, non) => { const im = new Image(); im.decoding = 'async'; im.onload = () => ok(im); im.onerror = () => { fichiers[i] = null; non(new Error('image ' + i)); }; im.src = '/images/tian/' + dossier + '/' + String(i).padStart(3, '0') + '.avif'; });
  }
  const utile = (i) => i % REPERES === 0 || Math.abs(i - centre) <= VOISINES;
  async function decoder(i) {
    enCours.add(i);
    try {
      const im = await fichier(i);
      await im.decode();   // hors du fil principal : la page ne se fige pas
      const b = await createImageBitmap(im);
      if (utile(i) && section.classList.contains('tian-anime')) { decodees.set(i, b); demander(); } else b.close();
    } finally { enCours.delete(i); }
  }
  /** Décode deux images à la fois, toujours la plus proche du point de lecture d'abord, puis les repères. */
  function suivante() {
    const manque = (i) => i >= 0 && i < N && !decodees.has(i) && !enCours.has(i) && !perdues.has(i);
    for (let d = 0; d <= VOISINES; d++) { if (manque(centre + d)) return centre + d; if (manque(centre - d)) return centre - d; }
    for (let i = 0; i < N; i += REPERES) if (manque(i)) return i;
    return -1;
  }
  function approvisionner() {
    while (commence && !fini && enCours.size < 2) {
      const i = suivante();
      if (i < 0) return;
      decoder(i).catch(() => { perdues.add(i); }).then(approvisionner);
    }
  }
  function autour(i) {
    centre = i;
    for (const [k, b] of decodees) if (!utile(k)) { b.close(); decodees.delete(k); }
    approvisionner();
  }
  function plusProche(i) { for (let d = 0; d < N; d++) { if (decodees.has(i - d)) return i - d; if (decodees.has(i + d)) return i + d; } return -1; }
  async function charger() {
    if (commence || fini) return;
    commence = true; approvisionner();
    const ordre = []; for (const pas of [REPERES, 4, 2, 1]) for (let i = 0; i < N; i += pas) if (!ordre.includes(i)) ordre.push(i);
    let k = 0;
    const file = async () => { while (k < ordre.length && !fini) await fichier(ordre[k++]).catch(() => {}); };
    await Promise.all([file(), file(), file()]);
  }

  // ---------- le dessin ----------
  /** Le canvas garde la taille des images ; c'est le CSS qui l'agrandit, sans rien recalculer à chaque image. */
  function mesurer() {
    L = scene.clientWidth; H = scene.clientHeight;
    let cote, x, y;
    if (large.matches) { const haut = 64; cote = Math.min((H - haut) * 1.06, L * .66, 980); x = Math.min(L * .69, L / 2 + 400) - cote / 2; y = haut + (H - haut - cote) / 2; }
    else { cote = Math.min(L * 1.12, H * .7); x = (L - cote) / 2; y = H * .27 + Math.max(0, H * .68 - cote) / 2; }
    hauts = blocs.map((b) => b.offsetTop); milieux = blocs.map((b, k) => hauts[k] + b.offsetHeight / 2);
    for (const [nom, v] of [['--x', x], ['--y', y], ['--cote', cote]]) toile.style.setProperty(nom, Math.round(v) + 'px');
  }
  function dessiner() {
    const i = Math.round(avancement * (N - 1));
    if (i !== centre) autour(i);
    section.classList.toggle('tian-fini', i > 112);
    const haut = section.getBoundingClientRect().top;   // le texte d'un bloc se montre quand le bloc a dépassé le plat, et s'efface avant l'arrivée du légume
    blocs.forEach((b, k) => b.classList.toggle('ici', haut + hauts[k] < H * .05 && (k === blocs.length - 1 || haut + hauts[k] + b.offsetHeight > H * .5)));
    const j = plusProche(i);
    if (j < 0 || j === dessinee) return;
    dessinee = j;
    c.clearRect(0, 0, toile.width, toile.height); c.drawImage(decodees.get(j), 0, 0);
  }
  /** Quand un bloc est au milieu de l'écran, le plat en est à l'image écrite dans son data-image. Il s'y attarde un peu. */
  function voulu() {
    const y = H / 2 - section.getBoundingClientRect().top;
    if (y <= milieux[0]) return reperes[0] / (N - 1);
    for (let k = 1; k < milieux.length; k++) {
      if (y < milieux[k]) { const t = borne((y - milieux[k - 1]) / (milieux[k] - milieux[k - 1])); return (reperes[k - 1] + (reperes[k] - reperes[k - 1]) * (.45 * t + .55 * doux(t))) / (N - 1); }
    }
    return 1;
  }
  function boucle() {
    const v = voulu(), ecart = v - avancement;
    avancement = Math.abs(ecart) < .0004 ? v : avancement + ecart * .16;
    dessiner();
    if (visible && avancement !== v) requestAnimationFrame(boucle); else tourne = false;
  }
  function demander() { if (!tourne && visible) { tourne = true; requestAnimationFrame(boucle); } }

  // ---------- la mise en route ----------
  toile.width = toile.height = dossier === 'g' ? 1000 : 640;
  mesurer(); avancement = voulu(); dessiner();
  decoder(0).catch(arreter);   // un navigateur sans AVIF garde la version fixe
  addEventListener('resize', () => { mesurer(); demander(); });
  addEventListener('scroll', () => { charger(); demander(); }, { passive: true });
  if (scrollY > 0) charger();
  new IntersectionObserver((e) => { visible = e[0].isIntersecting; demander(); }).observe(section);
  calme.addEventListener('change', () => { if (calme.matches) arreter(); });
})();
