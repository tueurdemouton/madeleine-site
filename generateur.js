/* Le générateur de menus sans compte : le questionnaire, la semaine, les remplacements.
   Le serveur ne garde rien (POST /onboarding/preview-week) ; la semaine reste dans cet onglet. */
(function () {
  'use strict';
  const M = window.Madeleine, { h, vider } = M;
  const formulaire = document.querySelector('#questionnaire'), resultat = document.querySelector('#resultat');
  if (!M || !formulaire || !resultat) return;
  const madeleine = document.querySelector('#generateur-mascotte'), bouton = formulaire.querySelector('[type="submit"]');
  const compteur = formulaire.querySelector('#personnes'), erreur = formulaire.querySelector('.formulaire-erreur');
  const montant = formulaire.querySelector('[name="budget"]');
  let demande = null, tableau = null, occupe = false;

  // Les sept prochains soirs, à partir de demain
  const jours = Array.from({ length: 7 }, (_, i) => M.dansJours(i + 1));
  vider(formulaire.querySelector('#soirs'), jours.map((d) => h('label.puce', null,
    h('input', { type: 'checkbox', name: 'soir', value: d, checked: true }),
    h('span', null, h('b', null, M.majuscule(M.nomJour(d)).slice(0, 3)), ' ', h('small', null, String(Number(d.slice(8))))))));
  formulaire.querySelectorAll('#soirs input').forEach((x, i) => x.setAttribute('aria-label', `${M.nomJour(jours[i])} ${M.dateCourte(jours[i])}`));

  function regler(n) {
    const v = Math.min(10, Math.max(1, n));
    compteur.value = v;
    compteur.textContent = `${v} ${v > 1 ? 'personnes' : 'personne'}`;
    compteur.dataset.n = v;
  }
  formulaire.querySelectorAll('[data-pas]').forEach((b) => b.addEventListener('click', () => regler(Number(compteur.dataset.n) + Number(b.dataset.pas))));
  const depuis = /personnes=(\d+)/.exec(location.hash);
  regler(depuis ? Number(depuis[1]) : 4);
  // Les menus déjà composés ouvrent le questionnaire avec leurs réglages : #personnes=4&budget=50&regime=gluten_free
  const plafond = /budget=(\d+)/.exec(location.hash), regime = /regime=([a-z_]+)/.exec(location.hash);
  if (plafond) montant.value = plafond[1];
  formulaire.querySelectorAll('[name="regime"]').forEach((x) => { if (regime && x.value === regime[1]) x.checked = true; });

  const coches = (nom) => [...formulaire.querySelectorAll(`input[name="${nom}"]:checked`)].map((x) => x.value);
  const reponses = () => ({ personnes: Number(compteur.dataset.n), soirs: coches('soir'), minutes: Number(coches('minutes')[0] || 45), budget: Number(montant.value) || null, regimes: coches('regime'),
    allergies: coches('allergie'), cuisines: coches('cuisine'), four: formulaire.querySelector('[name="four"]').checked });

  async function corps(a) {
    const c = await M.corpsDesReponses(a);
    return { household: c.household, utensils: c.utensils, cuisines: c.cuisines, members: [{ allergies: c.allergies, diets: c.diets }],
      draft: { week_start_date: jours[0], dinner_dates: a.soirs } };
  }
  const attendre = (ms) => new Promise((r) => setTimeout(r, ms));

  formulaire.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (occupe) return;
    const a = reponses();
    erreur.hidden = true;
    if (!a.soirs.length) { erreur.textContent = 'Choisissez au moins un soir.'; erreur.hidden = false; return; }
    const refuse = !montant.validity.valid;
    montant.removeAttribute('aria-invalid');
    if (refuse) { montant.setAttribute('aria-invalid', 'true'); erreur.textContent = 'Indiquez un budget entre 5 et 1 000 €, sans centimes, ou laissez vide.'; erreur.hidden = false; montant.focus(); return; }
    occupe = true; bouton.disabled = true; bouton.textContent = 'Madeleine cuisine…';
    window.Mascotte.etat(madeleine, 'cooking');
    resultat.hidden = false;
    vider(resultat, h('div.attente', null, M.mascotte('running'), h('p', { role: 'status' }, 'Madeleine parcourt le catalogue…')));
    resultat.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
    try {
      const envoi = await corps(a);
      const [t] = await Promise.all([M.public('POST', '/onboarding/preview-week', envoi), attendre(900)]);
      demande = { reponses: a, envoi }; tableau = t;
      window.Mascotte.etat(madeleine, 'celebrating');
      setTimeout(() => window.Mascotte.etat(madeleine, 'happy'), 4000);
      montrer(true);
    } catch (x) {
      window.Mascotte.etat(madeleine, 'sad');
      vider(resultat, h('div.attente', { role: 'alert' }, M.mascotte('sad'), h('p', null, x.code === 'NO_CANDIDATE_RECIPES'
        ? 'Aucun plat ne respecte tous ces choix. Donnez un peu plus de temps, ou retirez une envie de cuisine.' : x.message),
        h('button.bouton', { type: 'button', onclick: () => { formulaire.scrollIntoView({ block: 'start' }); compteur.focus(); } }, 'Modifier mes réponses')));
    } finally { occupe = false; bouton.disabled = false; bouton.textContent = 'Composer ma semaine'; }
  });

  const soirs = () => tableau.slots.filter((s) => s.meal);
  const montres = () => soirs().map((s) => ({ date: s.date, slot: 'dinner', recipe_id: s.meal.recipe_id, accompaniment_key: s.meal.accompaniment ? s.meal.accompaniment.key : null }));

  async function remplacer(s) {
    try {
      const suite = await M.public('POST', '/onboarding/preview-week/replace', { ...demande.envoi, meals: montres(), night: s.date, slot: 'dinner' });
      const nouveau = (suite.slots.find((x) => x.date === s.date) || {}).meal;
      tableau = suite;
      montrer(false, s.date);
      M.dire(nouveau && nouveau.recipe_id !== s.meal.recipe_id ? `${M.majuscule(M.nomJour(s.date))} : ${nouveau.title_fr}` : 'Aucun autre plat ne convient à ce soir-là.');
    } catch (x) { M.dire(x.message); }
  }

  function montrer(premiere, touche) {
    const a = demande.reponses, n = soirs().length, prix = M.budget(soirs()), sansPrix = soirs().filter((s) => !s.meal.estimated_cost_eur).length;
    M.gardee.ecrire({ reponses: a, debut: jours[0], repas: montres(), plats: soirs().map((s) => s.meal.title_fr) });
    const liste = M.semaine(soirs(), { remplacer, ouvrir: (s) => M.fiche(s.meal.recipe_id, { portions: s.servings }) });
    if (premiere) liste.classList.add('semaine-arrive');
    vider(resultat,
      h('div.resultat-tete', null,
        h('h2', { tabindex: '-1' }, n > 1 ? `Vos ${n} dîners sont prêts` : 'Votre dîner est prêt'),
        h('p', null, [`Pour ${a.personnes} ${a.personnes > 1 ? 'personnes' : 'personne'}`, prix ? `, ${prix} de courses` : '', a.budget ? `, avec un budget de ${a.budget} €` : '', '. Touchez un plat pour voir sa recette.'].join(''))),
      ...(tableau.warnings || []).map((t) => h('p.avertissement', null, t)),
      a.budget && sansPrix ? h('p.avertissement', null, `${sansPrix > 1 ? `${sansPrix} plats n’ont` : 'Un plat n’a'} pas de prix connu : à ajouter à votre budget.`) : null,
      liste,
      h('div.resultat-suite', null,
        h('div', null, h('h3', null, 'Gardez cette semaine'),
          h('p', null, 'Avec un compte gratuit, Madeleine enregistre vos menus et prépare la liste de courses, rangée par rayon. Vous retrouvez tout dans l’application.')),
        h('div.resultat-actions', null,
          h('a.bouton', { href: '/mon-espace/#garder' }, 'Garder ma semaine'),
          h('button.bouton-second', { type: 'button', onclick: () => print() }, 'Imprimer'))),
      soirs().some((s) => s.meal && s.meal.estimated_cost_eur) ? h('p.resultat-note', null, 'Prix estimés d’après les données ouvertes d’Open Prices ; ils varient selon les magasins.') : null);
    if (premiere) resultat.querySelector('h2').focus({ preventScroll: true });
    else if (touche) { const i = soirs().findIndex((s) => s.date === touche); const b = resultat.querySelectorAll('.soir')[i]; if (b) { b.classList.add('soir-nouveau'); const r = b.querySelector('.soir-remplacer'); if (r) r.focus({ preventScroll: true }); } }
  }
})();
