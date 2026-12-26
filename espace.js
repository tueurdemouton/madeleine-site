/* Mon espace : la connexion, puis la semaine, les recettes et les courses du foyer.
   Le même compte et les mêmes données que l'application. */
(function () {
  'use strict';
  const M = window.Madeleine, { h, vider } = M;
  const racine = document.querySelector('#espace');
  if (!M || !racine) return;

  const etat = { moi: null, foyer: null, foyers: [] };
  const REGLES = [['8 caractères', (m) => m.length >= 8], ['une majuscule', (m) => /\p{Lu}/u.test(m)], ['une minuscule', (m) => /\p{Ll}/u.test(m)],
    ['un chiffre', (m) => /\p{Nd}/u.test(m)], ['un caractère spécial', (m) => /[^\p{L}\p{N}\s]/u.test(m)]];
  const manque = (m) => REGLES.filter(([, ok]) => !ok(m)).map(([nom]) => nom);

  // ---------- les formulaires ----------
  /** Un formulaire d'une étape. `action(valeurs)` : la promesse à attendre ; son erreur s'affiche dans la page. */
  function etape({ titre, texte, champs, bouton, action, suites, humeur }) {
    const alerte = h('p.formulaire-erreur', { role: 'alert', hidden: true });
    const envoyer = h('button.bouton', { type: 'submit' }, bouton);
    const lignes = champs.map((c) => {
      if (c.type === 'checkbox') return h('label.case', null, h('input', { type: 'checkbox', name: c.nom, checked: !!c.valeur }), h('span', null, c.label));
      const id = 'champ-' + c.nom, aide = c.aide && h('small', { id: id + '-aide' }, c.aide);
      const saisie = h('input', { id, name: c.nom, type: c.type || 'text', autocomplete: c.auto, required: c.requis !== false, value: c.valeur || '', inputmode: c.clavier || null,
        maxlength: String(c.max || 254), readonly: c.fixe || null, 'aria-describedby': aide ? id + '-aide' : null, autocapitalize: c.type === 'text' ? null : 'none', spellcheck: 'false' });
      const montrer = c.type === 'password' && h('button.montrer', { type: 'button', 'aria-pressed': 'false', onclick: (e) => {
        const vu = saisie.type === 'password'; saisie.type = vu ? 'text' : 'password'; e.currentTarget.textContent = vu ? 'Masquer' : 'Afficher'; e.currentTarget.setAttribute('aria-pressed', String(vu));
      } }, 'Afficher');
      return h('div.champ', null, h('label', { for: id }, c.label), h('div.champ-saisie', null, saisie, montrer), aide);
    });
    const f = h('form', { novalidate: true, onsubmit: async (e) => {
      e.preventDefault();
      if (envoyer.disabled) return;
      const v = Object.fromEntries(champs.map((c) => [c.nom, c.type === 'checkbox' ? f.elements[c.nom].checked : c.type === 'password' ? f.elements[c.nom].value : f.elements[c.nom].value.trim()]));
      const vide = champs.find((c) => c.requis !== false && c.type !== 'checkbox' && !v[c.nom]);
      const refuser = (texte) => { alerte.textContent = texte; alerte.hidden = false; };
      alerte.hidden = true;
      if (vide) { refuser(`Il manque : ${vide.label.toLowerCase()}.`); f.elements[vide.nom].focus(); return; }
      const adresse = champs.find((c) => c.type === 'email');
      if (adresse && !f.elements[adresse.nom].checkValidity()) { refuser('Cette adresse e-mail semble incomplète.'); f.elements[adresse.nom].focus(); return; }
      envoyer.disabled = true; envoyer.textContent = 'Un instant…';
      try { await action(v); } catch (x) { refuser(x.message); } finally { envoyer.disabled = false; envoyer.textContent = bouton; }
    } }, lignes, alerte, envoyer);
    vider(racine, h('div.connexion', null,
      h('div.connexion-scene', null, M.mascotte(humeur || 'happy')),
      h('div.connexion-carte', null, h('h1', null, titre), texte && h('p', null, texte), f, suites && h('div.connexion-suites', null, suites))));
    const premier = f.querySelector('input:not([readonly]):not([type="checkbox"])');
    if (premier && matchMedia('(pointer: fine)').matches) premier.focus();
  }
  const lien = (texte, action) => h('button.lien-bouton', { type: 'button', onclick: action }, texte);
  const enAttente = () => { const g = M.gardee.lire(); return g && g.repas && g.repas.length ? g : null; };

  function demanderAdresse(valeur) {
    const g = enAttente();
    etape({ titre: g ? 'Gardez votre semaine' : 'Mon espace', texte: g ? 'Votre adresse suffit pour commencer. Vos dîners vous attendent juste après.' : 'Le même compte que dans l’application. Pas encore de compte ? Il se crée ici.',
      champs: [{ nom: 'email', label: 'Adresse e-mail', type: 'email', auto: 'username', valeur, clavier: 'email' }], bouton: 'Continuer',
      action: async ({ email }) => {
        const s = await M.public('POST', '/auth/email-status', { email });
        if (!s.exists) creer(email);
        else if (s.has_password) motDePasse(email);
        else sansMotDePasse(email);
      } });
  }
  async function connecter(email, password, rester) {
    try { M.session.garder(await M.public('POST', '/auth/login', { email, password }), rester); }
    catch (x) { throw x.statut === 401 ? new M.Erreur(401, x.code, 'Le mot de passe ne correspond pas à cette adresse.') : x; }
    await entrer();
  }
  const RESTER = { nom: 'rester', type: 'checkbox', label: 'Rester connecté sur cet appareil' };
  function motDePasse(email, note) {
    etape({ titre: 'Bon retour', texte: note, champs: [{ nom: 'email', label: 'Adresse e-mail', type: 'email', auto: 'username', valeur: email, fixe: true }, { nom: 'mdp', label: 'Mot de passe', type: 'password', auto: 'current-password', max: 1024 }, RESTER],
      bouton: 'Se connecter', action: (v) => connecter(email, v.mdp, v.rester),
      suites: [lien('Mot de passe oublié', () => demanderCode(email)), lien('Changer d’adresse', () => demanderAdresse(email))] });
  }
  function creer(email) {
    etape({ titre: 'Créer votre compte', texte: 'Il servira aussi dans l’application, sur iPhone et Android.', humeur: 'celebrating',
      champs: [{ nom: 'email', label: 'Adresse e-mail', type: 'email', auto: 'username', valeur: email, fixe: true }, { nom: 'prenom', label: 'Prénom', auto: 'given-name', max: 100 },
        { nom: 'mdp', label: 'Mot de passe', type: 'password', auto: 'new-password', max: 128, aide: 'Au moins 8 caractères, avec une majuscule, une minuscule, un chiffre et un caractère spécial.' }, RESTER],
      bouton: 'Créer mon compte',
      action: async (v) => {
        const m = manque(v.mdp);
        if (m.length) throw new Error(`Il manque au mot de passe : ${m.join(', ')}.`);
        await M.public('POST', '/users/', { email, password: v.mdp, display_name: v.prenom });
        etat.prenom = v.prenom;
        await connecter(email, v.mdp, v.rester);
      },
      suites: [h('p', null, 'Vos réponses servent à préparer vos menus, rien d’autre. ', h('a', { href: '/confidentialite.html' }, 'Politique de confidentialité')), lien('Changer d’adresse', () => demanderAdresse(email))] });
  }
  function sansMotDePasse(email) {
    etape({ titre: 'Ajoutez un mot de passe', texte: 'Ce compte a été créé avec Google ou Apple dans l’application. Pour l’ouvrir ici, recevez un code par e-mail et choisissez un mot de passe. Google ou Apple continueront de marcher dans l’app.',
      champs: [{ nom: 'email', label: 'Adresse e-mail', type: 'email', auto: 'username', valeur: email, fixe: true }], bouton: 'Recevoir le code', humeur: 'thinking',
      action: () => envoyerCode(email), suites: [lien('Changer d’adresse', () => demanderAdresse(email))] });
  }
  function demanderCode(email) {
    etape({ titre: 'Mot de passe oublié', texte: 'Nous envoyons un code à cette adresse. Il est valable 30 minutes.', humeur: 'thinking',
      champs: [{ nom: 'email', label: 'Adresse e-mail', type: 'email', auto: 'username', valeur: email }], bouton: 'Recevoir le code', action: (v) => envoyerCode(v.email), suites: [lien('Retour', () => motDePasse(email))] });
  }
  async function envoyerCode(email) {
    await M.public('POST', '/auth/password-reset/request', { email });
    etape({ titre: 'Consultez vos e-mails', texte: `Le code est parti à ${email}. Changer le mot de passe déconnecte vos autres appareils.`,
      champs: [{ nom: 'code', label: 'Code reçu', auto: 'one-time-code', max: 40 }, { nom: 'mdp', label: 'Nouveau mot de passe', type: 'password', auto: 'new-password', max: 128, aide: 'Au moins 8 caractères, avec une majuscule, une minuscule, un chiffre et un caractère spécial.' }],
      bouton: 'Enregistrer le mot de passe',
      action: async (v) => {
        const m = manque(v.mdp);
        if (m.length) throw new Error(`Il manque au mot de passe : ${m.join(', ')}.`);
        try { await M.public('POST', '/auth/password-reset/confirm', { code: v.code, new_password: v.mdp }); }
        catch (x) { throw x.code === 'CODE_INVALID' ? new Error('Ce code n’est pas valable, ou il a expiré. Demandez-en un nouveau.') : x; }
        await connecter(email, v.mdp, false);
      }, suites: [lien('Renvoyer un code', () => demanderCode(email))] });
  }

  // ---------- l'entrée : le compte, le foyer, la semaine gardée ----------
  const patienter = (texte, humeur) => vider(racine, h('div.attente', { role: 'status' }, M.mascotte(humeur || 'running'), h('p', null, texte)));
  function panne(x, refaire) {
    if (x.statut === 401) { M.session.oublier(); demanderAdresse(); M.dire(x.message); return; }
    vider(racine, h('div.attente', { role: 'alert' }, M.mascotte('sad'), h('p', null, x.message), h('button.bouton', { type: 'button', onclick: refaire }, 'Réessayer'), lien('Se déconnecter', quitter)));
  }
  async function quitter() { await M.session.fermer(); etat.moi = etat.foyer = null; history.replaceState(null, '', location.pathname); demanderAdresse(); }

  async function entrer() {
    patienter('Madeleine met la table…');
    try {
      etat.moi = await M.compte('GET', '/users/me');
      etat.foyers = await M.compte('GET', '/users/me/households');
      const choisi = localStorage.getItem('madeleine.foyer');
      etat.foyer = etat.foyers.find((f) => f.household_id === choisi) || etat.foyers[0] || null;
      const g = enAttente();
      if (g && await garderSemaine(g)) { aller('semaine'); return; }
      if (!etat.foyer) { sansFoyer(); return; }
      afficher();
    } catch (x) { panne(x, entrer); }
  }

  function sansFoyer() {
    vider(racine, h('div.attente', null, M.mascotte('happy'), h('h1', null, `Bienvenue${etat.moi.display_name ? ', ' + etat.moi.display_name : ''}`),
      h('p', null, 'Il reste à dire à Madeleine qui mange, quels soirs et ce qu’il faut éviter. Deux minutes suffisent.'),
      h('a.bouton', { href: '/generateur-de-menus/' }, 'Composer ma première semaine'), lien('Se déconnecter', quitter)));
  }

  /** Enregistre la semaine composée sans compte. Un foyer existant garde ses réglages : seuls les plats y sont posés. */
  async function garderSemaine(g) {
    const a = g.reponses;
    if (g.debut < M.dansJours(0)) { M.gardee.oublier(); return false; }
    // un foyer créé ici mais dont les réglages n'ont pas tous été enregistrés (réseau coupé) : on les renvoie
    const inacheve = etat.foyer && g.foyerNeuf === etat.foyer.household_id;
    if (etat.foyer && !inacheve) {
      if (!etat.foyer.can_manage) { M.gardee.oublier(); M.dire('Seul un adulte du foyer peut changer la semaine.'); return false; }
      const brouillons = await M.compte('GET', `/households/${etat.foyer.household_id}/meal-plans?status=draft&limit=1`);
      const suite = brouillons.items.length ? `remplacera le brouillon en cours de « ${etat.foyer.name} »` : `deviendra un brouillon pour « ${etat.foyer.name} »`;
      if (!await demander('Ajouter ces menus à votre foyer ?', `La semaine que vous venez de composer ${suite}. Vos allergies et vos goûts enregistrés ne changent pas.`, 'Ajouter ces menus', 'Ne pas les garder')) { M.gardee.oublier(); return false; }
    }
    patienter('Madeleine enregistre votre semaine…', 'cooking');
    if (!etat.foyer || inacheve) {
      const c = await M.corpsDesReponses(a);
      let id = inacheve ? etat.foyer.household_id : null, moi = inacheve ? etat.foyer.member_id : null;
      if (!id) {
        const foyer = await M.compte('POST', '/households', { owner_display_name: etat.moi.display_name || etat.prenom || 'Moi', default_servings: a.personnes, max_cook_time_minutes: a.minutes, budget_per_week_eur: a.budget || null });
        id = foyer.id; moi = foyer.members[0].id;
        M.gardee.ecrire({ ...g, foyerNeuf: id });
      }
      // les allergies d'abord : rien n'est généré tant qu'elles ne sont pas enregistrées
      await M.compte('PUT', `/members/${moi}/allergies`, c.allergies);
      await M.compte('PUT', `/members/${moi}/diets`, c.diets);
      await M.compte('PUT', `/households/${id}/utensils`, c.utensils);
      await M.compte('PUT', `/members/${moi}/cuisines`, c.cuisines);
      etat.foyers = await M.compte('GET', '/users/me/households');
      etat.foyer = etat.foyers.find((f) => f.household_id === id);
      await M.compte('PATCH', `/members/${moi}`, { onboarding_complete: true }).catch(() => null);
    }
    const plan = await M.compte('POST', '/meal-plans/drafts', { household_id: etat.foyer.household_id, week_start_date: g.debut, dinner_dates: g.repas.map((r) => r.date), servings: a.personnes });
    let refuses = 0;
    for (const r of g.repas) {
      try {
        await M.compte('PUT', `/meal-plans/${plan.meal_plan_id}/nights/${r.date}/recipe?slot=dinner`, { recipe_id: r.recipe_id });
        if (r.accompaniment_key) await M.compte('PUT', `/meal-plans/${plan.meal_plan_id}/nights/${r.date}/accompaniment?slot=dinner`, { key: r.accompaniment_key }).catch(() => null);
      } catch (x) { if (x.statut === 401 || x.statut === 0) throw x; refuses += 1; }
    }
    M.gardee.oublier();
    M.dire(refuses ? `Semaine enregistrée. ${refuses} ${refuses > 1 ? 'plats ne convenaient' : 'plat ne convenait'} pas à votre foyer : Madeleine en a proposé d’autres.` : 'Votre semaine est enregistrée.');
    return true;
  }

  function demander(titre, texte, oui, non) {
    return new Promise((r) => {
      let reponse = false;
      const d = h('dialog.question', { 'aria-label': titre }, h('h2', null, titre), h('p', null, texte),
        h('div.question-actions', null, h('button.bouton', { type: 'button', onclick: () => { reponse = true; d.close(); } }, oui), h('button.bouton-second', { type: 'button', onclick: () => d.close() }, non || 'Annuler')));
      d.addEventListener('close', () => { d.remove(); r(reponse); });
      document.body.append(d); d.showModal();
    });
  }

  // ---------- les pages ----------
  const PAGES = { semaine: ['Ma semaine', pageSemaine], recettes: ['Recettes', pageRecettes], courses: ['Courses', pageCourses], compte: ['Compte', pageCompte] };
  const ici = () => { const x = location.hash.slice(1).split('?')[0]; return PAGES[x] ? x : 'semaine'; };
  const aller = (p) => { if (ici() === p && location.hash) afficher(); else location.hash = p; };
  let numero = 0;
  async function afficher() {
    if (!etat.foyer) { if (etat.moi) sansFoyer(); return; }
    const page = ici(), tour = ++numero;
    const zone = h('div.espace-page', null, h('div.attente', { role: 'status' }, M.mascotte('running'), h('p', null, 'Un instant…')));
    vider(racine,
      h('nav.espace-nav', { 'aria-label': 'Mon espace' }, Object.entries(PAGES).map(([cle, [nom]]) => h('a', { href: '#' + cle, 'aria-current': cle === page ? 'page' : null }, nom))), zone);
    const rendre = (...x) => { if (tour === numero) vider(zone, ...x); };
    try { await PAGES[page][1](rendre); }
    catch (x) { if (tour === numero) { if (x.statut === 401) panne(x, entrer); else rendre(h('div.attente', { role: 'alert' }, M.mascotte('sad'), h('p', null, x.message), h('button.bouton', { type: 'button', onclick: afficher }, 'Réessayer'))); } }
  }
  addEventListener('hashchange', () => { if (M.session.ouverte() && etat.moi) { afficher(); scrollTo(0, 0); } });

  /** La semaine en cours (ou la prochaine validée) et le brouillon, s'ils existent. */
  async function lireSemaines() {
    const base = `/households/${etat.foyer.household_id}/meal-plans`;
    const [actives, brouillons] = await Promise.all([M.compte('GET', base + '?status=active&limit=10'), M.compte('GET', base + '?status=draft&limit=1')]);
    // une semaine compte sept jours ; le serveur n'en donne que le premier
    for (const p of [...actives.items, ...brouillons.items]) p.fin = M.plusJours(p.week_start_date, 6);
    const auj = M.dansJours(0), vivantes = actives.items.filter((p) => p.fin >= auj).sort((a, b) => a.week_start_date < b.week_start_date ? -1 : 1);
    return { actives: vivantes, brouillon: brouillons.items.find((p) => p.fin >= auj) || null };
  }
  const titrePage = (titre, texte, ...actions) => h('header.espace-tete', null, h('div', null, h('h1', null, titre), texte && h('p', null, texte)), actions.length > 0 && h('div.espace-actions', null, actions));
  const periode = (p) => `Du ${M.dateCourte(p.week_start_date)} au ${M.dateCourte(p.fin)}`;

  async function pageSemaine(rendre, choix) {
    const { actives, brouillon } = await lireSemaines();
    const semaines = [...actives, ...(brouillon ? [brouillon] : [])], peut = etat.foyer.can_manage;
    const plan = semaines.find((p) => p.meal_plan_id === choix) || brouillon || actives[0];
    const composer = async (e) => {
      if (brouillon && !await demander('Recommencer le brouillon ?', 'Madeleine composera de nouveaux menus à la place de ceux du brouillon.', 'Recomposer')) return;
      const b = e.target; b.disabled = true; b.textContent = 'Madeleine cuisine…';
      rendre(h('div.attente', { role: 'status' }, M.mascotte('cooking'), h('p', null, 'Madeleine compose vos menus…')));
      try { const t = await M.compte('POST', '/meal-plans/drafts', { household_id: etat.foyer.household_id }); await pageSemaine(rendre, t.meal_plan_id); }
      catch (x) { M.dire(x.message); await pageSemaine(rendre, choix); }
    };
    if (!plan) {
      rendre(titrePage('Ma semaine'), h('div.attente', null, M.mascotte('happy'), h('p', null, peut ? 'Aucune semaine en cours. Madeleine peut en composer une avec les goûts et les allergies de votre foyer.' : 'Aucune semaine en cours. Un adulte du foyer peut en composer une.'),
        peut && h('button.bouton', { type: 'button', onclick: composer }, 'Composer ma semaine')));
      return;
    }
    let tableau = await M.compte('GET', `/meal-plans/${plan.meal_plan_id}/week`);
    const estBrouillon = plan.status === 'draft';
    const dessiner = () => {
      const tous = [...(tableau.lunch_slots || []), ...tableau.slots].sort((a, b) => a.date === b.date ? (a.meal_slot === 'lunch' ? -1 : 1) : a.date < b.date ? -1 : 1);
      const remplacer = async (s) => {
        try {
          const avant = s.meal.recipe_id;
          tableau = await M.compte('POST', `/meal-plans/${plan.meal_plan_id}/nights/${s.date}/replace?slot=${s.meal_slot || 'dinner'}`);
          dessiner();
          const n = [...(tableau.lunch_slots || []), ...tableau.slots].find((x) => x.date === s.date && x.meal_slot === s.meal_slot);
          M.dire(n && n.meal && n.meal.recipe_id !== avant ? `${M.majuscule(M.nomJour(s.date))} : ${n.meal.title_fr}` : 'Aucun autre plat ne convient à ce soir-là.');
        } catch (x) { M.dire(x.message); }
      };
      const valider = async (e) => {
        const b = e.target; b.disabled = true; b.textContent = 'Madeleine fait la liste…';
        try { await M.compte('POST', `/meal-plans/${plan.meal_plan_id}/validate`); M.dire('Semaine validée : la liste de courses est prête.'); location.hash = 'courses'; }
        catch (x) { M.dire(x.message); b.disabled = false; b.textContent = 'Valider et faire la liste'; }
      };
      rendre(
        titrePage(estBrouillon ? 'Votre brouillon' : 'Ma semaine', periode(plan) + (M.budget(tous) ? `, ${M.budget(tous)}` : ''),
          peut && estBrouillon && h('button.bouton', { type: 'button', onclick: valider }, 'Valider et faire la liste'),
          !estBrouillon && h('a.bouton', { href: '#courses' }, 'Voir les courses'),
          peut && h('button.bouton-second', { type: 'button', onclick: composer }, estBrouillon ? 'Recomposer' : 'Composer la suivante')),
        semaines.length > 1 && h('div.choix-semaine', { role: 'group', 'aria-label': 'Choisir une semaine' }, semaines.map((p) => h('button', { type: 'button', 'aria-pressed': String(p === plan), onclick: () => pageSemaine(rendre, p.meal_plan_id).catch((x) => M.dire(x.message)) }, (p.status === 'draft' ? 'Brouillon : ' : '') + periode(p).toLowerCase()))),
        ...(tableau.warnings || []).map((t) => h('p.avertissement', null, t)),
        tous.some((s) => s.meal && s.meal.incompatible) && h('p.avertissement', null, 'Un plat ne convient plus à votre foyer (allergie, régime ou ingrédient exclu). Remplacez-le avant de cuisiner.'),
        M.semaine(tous, { remplacer: peut ? remplacer : null, ouvrir: (s) => M.fiche(s.meal.recipe_id, { portions: s.servings, connecte: true, actions: actionsRecette }) }));
    };
    dessiner();
  }

  /** Sur une fiche : « J'aime » et « Mettre dans ma semaine ». */
  function actionsRecette(r, boite) {
    const aimer = h('button.bouton-second', { type: 'button', onclick: async () => {
      aimer.disabled = true;
      try { await M.compte('POST', '/swipes', { member_id: etat.foyer.member_id, recipe_id: r.id, verdict: 'loved' }); aimer.textContent = 'Noté : vous aimez'; M.dire('Madeleine s’en souviendra pour vos prochaines semaines.'); }
      catch (x) { aimer.disabled = false; M.dire(x.message); }
    } }, 'J’aime ce plat');
    const mettre = etat.foyer.can_manage && h('button.bouton', { type: 'button', onclick: async () => {
      mettre.disabled = true;
      try {
        const { actives, brouillon } = await lireSemaines(), plan = brouillon || actives[0];
        if (!plan) { M.dire('Composez d’abord une semaine.'); return; }
        const t = await M.compte('GET', `/meal-plans/${plan.meal_plan_id}/week`), auj = M.dansJours(0);
        const jours = t.slots.filter((s) => s.date >= auj && !(s.meal && s.meal.is_cooked));
        mettre.replaceWith(h('fieldset.choix-soir', null, h('legend', null, 'Pour quel soir ?'), jours.map((s) => h('button', { type: 'button', onclick: async () => {
          try { await M.compte('PUT', `/meal-plans/${plan.meal_plan_id}/nights/${s.date}/recipe?slot=dinner`, { recipe_id: r.id }); boite.close(); M.dire(`${r.title_fr} : c’est prévu ${M.nomJour(s.date)}.`); if (ici() === 'semaine') afficher(); }
          catch (x) { M.dire(x.message); }
        } }, h('b', null, M.majuscule(M.nomJour(s.date))), h('small', null, s.meal ? 'à la place de ' + s.meal.title_fr : 'libre')))));
      } catch (x) { M.dire(x.message); } finally { mettre.disabled = false; }
    } }, 'Mettre dans ma semaine');
    return [mettre, aimer];
  }

  async function pageRecettes(rendre) {
    const FILTRES = [['Moins de 30 min', 'max_minutes', '30'], ['De saison', 'in_season', 'true'], ['Végétarien', 'diets', 'vegetarian'], ['Sans gluten', 'diets', 'gluten_free'], ['Sans porc', 'diets', 'pork_free'], ['Petit budget', 'budget', 'low']];
    const actifs = new Set(); let texte = '', debut = 0, tour = 0;
    const PAGE = 24, grille = h('ul.catalogue'), compte = h('p.catalogue-nombre', { role: 'status' }), plus = h('button.bouton-second', { type: 'button', hidden: true, onclick: () => charger(false) }, 'Voir plus de recettes');
    const carte = (r) => h('li', null, h('button.plat', { type: 'button', onclick: () => M.fiche(r.id, { connecte: true, actions: actionsRecette }) }, M.photo(r.image_url), h('span.soir-titre', null, r.title_fr),
      h('span.soir-infos', null, [M.duree(r.total_time_minutes), r.calories_per_serving && `${Math.round(r.calories_per_serving)} kcal`, r.nutri_score_grade && `Nutri-Score ${r.nutri_score_grade.toUpperCase()}`].filter(Boolean).map((x) => h('span', null, x)))));
    async function charger(neuf) {
      const mien = ++tour; if (neuf) debut = 0;
      const q = new URLSearchParams(); if (texte) q.set('q', texte);
      for (const i of actifs) q.append(FILTRES[i][1], FILTRES[i][2]);
      const n = new URLSearchParams(q); q.set('limit', String(PAGE)); q.set('offset', String(debut));
      plus.disabled = true; grille.setAttribute('aria-busy', 'true');
      try {
        const [liste, total] = await Promise.all([M.compte('GET', '/recipes?' + q), neuf ? M.compte('GET', '/recipes/count?' + n) : null]);
        if (mien !== tour) return;
        if (neuf) { grille.replaceChildren(); compte.textContent = total.count ? `${total.count.toLocaleString('fr-FR')} ${total.count > 1 ? 'recettes conviennent' : 'recette convient'} à votre foyer` : 'Aucune recette ne correspond. Essayez un autre ingrédient ou retirez un filtre.'; }
        grille.append(...liste.map(carte)); debut += liste.length; plus.hidden = liste.length < PAGE;
      } catch (x) { if (mien === tour) { if (x.statut === 401) panne(x, entrer); else compte.textContent = x.message; } }
      finally { if (mien === tour) { plus.disabled = false; grille.removeAttribute('aria-busy'); } }
    }
    let delai = 0;
    const recherche = h('input', { type: 'search', placeholder: 'Un plat ou un ingrédient', 'aria-label': 'Chercher un plat ou un ingrédient', maxlength: '100', oninput: (e) => { texte = e.target.value.trim(); clearTimeout(delai); delai = setTimeout(() => charger(true), 350); } });
    rendre(titrePage('Recettes', 'Tout le catalogue de Madeleine, sans les plats que votre foyer évite.'), h('div.recherche', null, recherche,
      h('div.puces', { role: 'group', 'aria-label': 'Filtres' }, FILTRES.map(([nom], i) => h('button.puce-bouton', { type: 'button', 'aria-pressed': 'false', onclick: (e) => { const oui = !actifs.has(i); if (oui) actifs.add(i); else actifs.delete(i); e.currentTarget.setAttribute('aria-pressed', String(oui)); charger(true); } }, nom)))), compte, grille, h('div.catalogue-plus', null, plus));
    await charger(true);
  }

  async function pageCourses(rendre) {
    const { actives } = await lireSemaines(), plan = actives.find((p) => p.grocery_list_id);
    if (!plan) {
      rendre(titrePage('Courses'), h('div.attente', null, M.mascotte('thinking'), h('p', null, 'La liste se fait toute seule quand vous validez une semaine.'), h('a.bouton', { href: '#semaine' }, 'Aller à ma semaine')));
      return;
    }
    let liste = await M.compte('GET', '/grocery-lists/' + plan.grocery_list_id);
    const avance = h('p.courses-avance', { role: 'status' }), barre = h('progress', { 'aria-label': 'Articles cochés' });
    const vivants = () => liste.items.filter((i) => !i.is_removed);
    const compter = () => { const t = vivants(), f = t.filter((i) => i.is_checked).length; barre.max = t.length || 1; barre.value = f; avance.textContent = f === t.length && t.length ? 'Tout est dans le panier.' : `${f} sur ${t.length} dans le panier`; };
    const ligne = (i) => {
      const c = h('input', { type: 'checkbox', checked: i.is_checked, onchange: async () => {
        const voulu = c.checked; i.is_checked = voulu; compter();
        try { await M.compte('PATCH', `/grocery-lists/${liste.grocery_list_id}/items/${i.id}`, { is_checked: voulu }); }
        catch (x) { i.is_checked = c.checked = !voulu; compter(); M.dire(x.message); }
      } });
      return h('li', null, h('label', null, c, h('span', null, M.majuscule(i.name_fr)), h('small', null, M.quantite(i.quantity, i.unit))));
    };
    const rayons = h('div.rayons');
    const dessiner = () => {
      const parId = new Map(liste.items.map((i) => [i.id, i]));
      const sections = (liste.sections || []).length ? liste.sections.map((s) => [s.name, s.items.map((i) => parId.get(i.id) || i)]) : [['Articles', liste.items]];
      vider(rayons, sections.map(([nom, items]) => [nom, items.filter((i) => !i.is_removed)]).filter(([, x]) => x.length).map(([nom, items]) => h('section.rayon', null, h('h2', null, nom), h('ul', null, items.map(ligne)))));
      compter();
    };
    const nouveau = h('input', { name: 'article', 'aria-label': 'Ajouter un article', placeholder: 'Ajouter un article', maxlength: '200', autocomplete: 'off' });
    const ajout = h('form.ajout', { onsubmit: async (e) => {
      e.preventDefault(); const nom = nouveau.value.trim(); if (!nom) return;
      try { await M.compte('POST', `/grocery-lists/${liste.grocery_list_id}/items`, { name_fr: nom }); nouveau.value = ''; liste = await M.compte('GET', '/grocery-lists/' + plan.grocery_list_id); dessiner(); M.dire(`${M.majuscule(nom)} : ajouté.`); }
      catch (x) { M.dire(x.message); }
    } }, nouveau, h('button.bouton', { type: 'submit' }, 'Ajouter'));
    rendre(titrePage('Courses', periode(plan), h('button.bouton-second', { type: 'button', onclick: () => print() }, 'Imprimer')), h('div.courses-tete', null, avance, barre), rayons, ajout);
    dessiner();
  }

  async function pageCompte(rendre) {
    const membres = await M.compte('GET', `/households/${etat.foyer.household_id}/members`);
    rendre(titrePage('Compte', etat.moi.email),
      h('section.compte-bloc', null, h('h2', null, etat.foyer.name), h('p', null, membres.filter((m) => m.is_active).map((m) => m.display_name).join(', ')),
        etat.foyers.length > 1 && h('label.champ', null, 'Foyer affiché', h('select', { onchange: (e) => { localStorage.setItem('madeleine.foyer', e.target.value); etat.foyer = etat.foyers.find((f) => f.household_id === e.target.value); afficher(); } }, etat.foyers.map((f) => h('option', { value: f.household_id, selected: f === etat.foyer }, f.name)))),
        h('p', null, 'Les profils, les allergies, le frigo et l’abonnement se règlent dans l’application.'), h('a.bouton', { href: '/telecharger.html' }, 'Télécharger l’app')),
      h('section.compte-bloc', null, h('h2', null, 'Cet appareil'), h('p', null, 'Sur un ordinateur partagé, pensez à vous déconnecter.'), h('button.bouton-second', { type: 'button', onclick: quitter }, 'Se déconnecter')));
  }

  if (M.session.ouverte()) entrer(); else demanderAdresse();
})();
