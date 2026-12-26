/* Le socle des pages qui parlent à l'API de Madeleine : appels, session, fiche recette, semaine.
   Utilisé par generateur.js et espace.js. Aucun innerHTML : tout texte venu du serveur passe par
   textContent. La CSP de ces pages n'autorise que l'API et le stockage des photos. */
(function () {
  'use strict';

  const API = 'https://api.madeleine-de-gout.com';
  const CLE = 'madeleine.session';

  // ---------- le DOM ----------
  /** h('p.classe', { attributs, onclick }, enfants…) */
  function h(nom, attributs, ...enfants) {
    const [balise, ...classes] = nom.split('.');
    const el = document.createElement(balise || 'div');
    if (classes.length) el.className = classes.join(' ');
    for (const [k, v] of Object.entries(attributs || {})) {
      if (v === null || v === undefined || v === false) continue;
      if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
      else if (k in el && typeof v !== 'string') el[k] = v;
      else el.setAttribute(k, v === true ? '' : v);
    }
    for (const enfant of enfants.flat(Infinity)) if (enfant !== null && enfant !== undefined && enfant !== false) el.append(enfant);
    return el;
  }
  const vider = (el, ...enfants) => { el.replaceChildren(...enfants.flat(Infinity).filter((x) => x !== null && x !== undefined && x !== false)); return el; };
  const mascotte = (etat, classe) => { const c = h('canvas.mascotte' + (classe ? '.' + classe : ''), { 'aria-hidden': 'true', 'data-mascotte': etat }); requestAnimationFrame(() => window.Mascotte && window.Mascotte.monter(c, etat)); return c; };

  // ---------- la session ----------
  // « Rester connecté » : localStorage ; sinon sessionStorage, oubliée à la fermeture de l'onglet.
  const lire = () => {
    for (const lieu of [sessionStorage, localStorage]) {
      try { const s = JSON.parse(lieu.getItem(CLE)); if (s && s.refresh) return { ...s, lieu }; } catch { /* une valeur abîmée ne compte pas */ }
    }
    return null;
  };
  const oublier = () => { sessionStorage.removeItem(CLE); localStorage.removeItem(CLE); };
  function garder(paire, rester) {
    const ancien = lire(), lieu = rester === undefined ? (ancien ? ancien.lieu : sessionStorage) : (rester ? localStorage : sessionStorage);
    if (rester !== undefined) oublier();
    lieu.setItem(CLE, JSON.stringify({ access: paire.access_token, refresh: paire.refresh_token, fin: Date.now() + paire.expires_in * 1000 }));
  }

  class Erreur extends Error {
    constructor(statut, code, message, details) { super(message); this.statut = statut; this.code = code; this.details = details; }
  }
  const PHRASES = {
    0: 'Le serveur ne répond pas. Vérifiez votre connexion, puis réessayez.',
    429: 'Beaucoup de demandes en peu de temps. Réessayez dans quelques minutes.',
    500: 'Le serveur a rencontré un problème. Réessayez dans un instant.',
  };

  async function envoyer(methode, chemin, corps, jeton) {
    let reponse;
    try {
      reponse = await fetch(API + chemin, {
        method: methode, credentials: 'omit', cache: 'no-store',
        headers: { ...(corps === undefined ? {} : { 'Content-Type': 'application/json' }), ...(jeton ? { Authorization: 'Bearer ' + jeton } : {}) },
        body: corps === undefined ? undefined : JSON.stringify(corps),
      });
    } catch { throw new Erreur(0, 'RESEAU', PHRASES[0]); }
    if (reponse.status === 204) return null;
    const donnees = await reponse.json().catch(() => null);
    if (reponse.ok) return donnees;
    const d = donnees || {};
    const phrase = reponse.status >= 500 ? PHRASES[500] : PHRASES[reponse.status] || (typeof d.detail === 'string' ? d.detail : 'La demande n’a pas abouti.');
    throw new Erreur(reponse.status, d.code, phrase, d.details);
  }

  /** Un seul rafraîchissement à la fois, tous onglets confondus : le serveur révoque un jeton rejoué. */
  function rafraichir(perime) {
    const faire = async () => {
      const s = lire();
      if (!s) throw new Erreur(401, 'SESSION', 'Votre session est terminée. Reconnectez-vous.');
      if (s.access !== perime && s.fin > Date.now() + 5000) return s.access;   // un autre onglet vient de le faire
      try {
        const paire = await envoyer('POST', '/auth/refresh', { refresh_token: s.refresh });
        garder(paire);
        return paire.access_token;
      } catch (e) {
        if (e.statut === 409) { const neuf = lire(); if (neuf && neuf.refresh !== s.refresh) return neuf.access; }
        if (e.statut === 401 || e.statut === 409) { oublier(); throw new Erreur(401, 'SESSION', 'Votre session est terminée. Reconnectez-vous.'); }
        throw e;
      }
    };
    return navigator.locks ? navigator.locks.request('madeleine.jeton', faire) : (rafraichir.enCours ||= faire().finally(() => { rafraichir.enCours = null; }));
  }

  /** Appel au nom du compte connecté ; 401 → un rafraîchissement, puis une seule nouvelle tentative. */
  async function compte(methode, chemin, corps) {
    const s = lire();
    if (!s) throw new Erreur(401, 'SESSION', 'Connectez-vous pour continuer.');
    const jeton = s.access && s.fin > Date.now() + 15000 ? s.access : await rafraichir(s.access);
    try { return await envoyer(methode, chemin, corps, jeton); }
    catch (e) {
      if (e.statut !== 401) throw e;
      return envoyer(methode, chemin, corps, await rafraichir(jeton));
    }
  }

  const session = {
    ouverte: () => !!lire(), garder, oublier,
    async fermer() {
      const s = lire();
      try { if (s) await compte('POST', '/auth/logout', { refresh_token: s.refresh }); } catch { /* le jeton s'éteindra seul */ }
      oublier();
    },
  };

  // ---------- les textes ----------
  const duree = (min) => { const t = Math.round(min), a = Math.floor(t / 60), b = t % 60; return a && b ? `${a} h ${String(b).padStart(2, '0')}` : a ? `${a} h` : `${b} min`; };
  const euros = (n) => n.toLocaleString('fr-FR', { style: 'currency', currency: 'EUR' });
  const nombre = (n) => (Math.round(n * 100) / 100).toLocaleString('fr-FR', { maximumFractionDigits: 2 });
  const jour = (iso) => new Date(iso + 'T12:00:00');
  const nomJour = (iso) => jour(iso).toLocaleDateString('fr-FR', { weekday: 'long' });
  const dateCourte = (iso) => jour(iso).toLocaleDateString('fr-FR', { day: 'numeric', month: 'long' });
  /** Une date ISO plus n jours. */
  function plusJours(iso, n) {
    const d = jour(iso);
    d.setDate(d.getDate() + n);
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  }
  /** La date d'aujourd'hui plus n jours, à l'heure de Paris (celle du serveur). */
  const dansJours = (n) => plusJours(new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Paris' }).format(new Date()), n);
  const UNITES = { g: ['g', 'g'], kg: ['kg', 'kg'], ml: ['ml', 'ml'], cl: ['cl', 'cl'], l: ['l', 'l'], tsp: ['c. à café', 'c. à café'], tbsp: ['c. à soupe', 'c. à soupe'],
    clove: ['gousse', 'gousses'], bunch: ['botte', 'bottes'], pinch: ['pincée', 'pincées'], sprig: ['brin', 'brins'], slice: ['tranche', 'tranches'],
    stalk: ['branche', 'branches'], fillet: ['filet', 'filets'], head: ['pièce', 'pièces'], leaf: ['feuille', 'feuilles'], piece: ['', ''] };
  function quantite(q, unite) {
    if (q === null || q === undefined) return '';
    let n = Number(q), u = unite;
    if (u === 'g' && n >= 1000) { n /= 1000; u = 'kg'; }
    if (u === 'ml' && n >= 1000) { n /= 1000; u = 'l'; }
    if (u === 'g' || u === 'ml') n = n >= 10 ? Math.round(n) : n;
    const noms = UNITES[u] || [u || '', u || ''];
    return `${nombre(n)} ${n >= 2 ? noms[1] : noms[0]}`.trim();
  }
  const majuscule = (t) => t ? t[0].toUpperCase() + t.slice(1) : '';
  const DIFFICULTE = { easy: 'Facile', medium: 'Intermédiaire', hard: 'Difficile' };

  // ---------- les images ----------
  /** La photo d'un plat, ou la mascotte qui cuisine quand le catalogue n'en a pas encore. */
  function photo(url, classe) {
    const cadre = h('span.photo' + (classe ? '.' + classe : ''));
    const sans = () => vider(cadre, mascotte('cooking')).classList.add('photo-sans');
    if (!url) { sans(); return cadre; }
    cadre.append(h('img', { src: url.startsWith('/') ? API + url : url, alt: '', loading: 'lazy', decoding: 'async', onerror: sans }));
    return cadre;
  }

  // ---------- la fiche d'une recette ----------
  /** Ouvre la fiche. `options` : { portions, connecte, actions: (recette) => [boutons] } */
  async function fiche(id, options = {}) {
    const boite = h('dialog.fiche', { 'aria-label': 'Recette' });
    const fermer = h('button.fiche-fermer', { type: 'button', 'aria-label': 'Fermer la recette', onclick: () => boite.close() }, '×');
    const corps = h('div.fiche-corps', { 'aria-live': 'polite' }, h('div.attente', null, mascotte('thinking'), h('p', null, 'Madeleine sort la recette…')));
    boite.append(fermer, corps);
    boite.addEventListener('close', () => boite.remove());
    boite.addEventListener('click', (e) => { if (e.target === boite) boite.close(); });
    document.body.append(boite);
    boite.showModal();
    try {
      const r = options.connecte ? await compte('GET', '/recipes/' + encodeURIComponent(id)) : await envoyer('GET', '/recipes/' + encodeURIComponent(id));
      boite.setAttribute('aria-label', r.title_fr);
      dessinerFiche(corps, r, options, boite);
    } catch (e) {
      vider(corps, h('div.attente', null, mascotte('sad'), h('p', null, e.message)));
    }
    return boite;
  }

  function dessinerFiche(corps, r, options, boite) {
    let portions = options.portions || r.servings || 4;
    const liste = h('div.fiche-ingredients');
    const affiche = h('output', null, '');
    const dessiner = () => {
      affiche.textContent = `${portions} ${portions > 1 ? 'personnes' : 'personne'}`;
      const k = portions / (r.servings || portions);
      const groupes = [...(r.ingredient_groups || [])].sort((a, b) => a.order - b.order);
      const lignes = (filtre) => h('ul', null, (r.ingredients || []).filter(filtre).map((i) => {
        const q = i.quantity === null || i.quantity === undefined ? (i.quantity_text_fr || '')
          : (k === 1 && i.quantity_text_fr) || quantite(i.scaling_mode === 'fixed' ? i.quantity : i.quantity * k, i.unit);
        return h('li', null, h('span.qte', null, q), h('span', null, majuscule(i.name_fr) + (i.preparation_fr ? ', ' + i.preparation_fr : '') + (i.is_optional ? ' (facultatif)' : '')));
      }));
      const connus = new Set(groupes.map((g) => g.group_key));
      vider(liste, groupes.length > 1
        ? [groupes.map((g) => [h('h4', null, g.name_fr), lignes((i) => i.group_key === g.group_key)]), (r.ingredients || []).some((i) => !connus.has(i.group_key)) && lignes((i) => !connus.has(i.group_key))]
        : lignes(() => true));
    };
    const regler = (d) => { portions = Math.min(12, Math.max(1, portions + d)); dessiner(); };
    dessiner();
    const faits = [
      ['Au total', duree(r.total_time_minutes)],
      r.active_time_minutes && r.active_time_minutes !== r.total_time_minutes && ['En cuisine', duree(r.active_time_minutes)],
      ['Difficulté', DIFFICULTE[r.difficulty] || r.difficulty],
      r.calories_per_serving && ['Par portion', `${Math.round(r.calories_per_serving)} kcal`],
      r.nutri_score_grade && ['Nutri-Score', r.nutri_score_grade.toUpperCase()],
    ].filter(Boolean);
    const actions = (options.actions ? options.actions(r, boite) : []).filter(Boolean);
    vider(corps,
      photo(r.image_url, 'fiche-photo'),
      h('div.fiche-texte', null,
        h('h2', null, r.title_fr),
        r.description_fr && h('p.fiche-chapo', null, r.description_fr),
        h('dl.fiche-faits', null, faits.map(([a, b]) => h('div', null, h('dt', null, a), h('dd', null, b)))),
        actions.length > 0 && h('div.fiche-actions', null, actions),
        h('div.fiche-colonnes', null,
          h('section', null,
            h('div.fiche-portions', null, h('h3', null, 'Ingrédients'),
              h('div.compteur', { role: 'group', 'aria-label': 'Nombre de personnes' },
                h('button', { type: 'button', 'aria-label': 'Une personne de moins', onclick: () => regler(-1) }, '−'), affiche,
                h('button', { type: 'button', 'aria-label': 'Une personne de plus', onclick: () => regler(1) }, '+'))),
            liste),
          h('section', null, h('h3', null, 'Préparation'),
            h('ol.fiche-etapes', null, [...(r.steps || [])].sort((a, b) => a.order - b.order).map((s) => h('li', null, s.instruction_fr))))),
        h('p.fiche-note', null, 'Allergies : lisez toujours les étiquettes des produits que vous achetez.')));
  }

  // ---------- la semaine, soir par soir ----------
  /** Le budget, sans jamais donner un faux total : « environ » si chaque plat a un prix, « au moins » s'il en
      manque quelques-uns, rien si moins de la moitié des plats en ont un. */
  function budget(soirs) {
    const plats = soirs.filter((s) => s.meal && !s.meal.leftover_id), connus = plats.filter((s) => s.meal.estimated_cost_eur);
    if (!connus.length || connus.length * 2 < plats.length) return '';
    return `${connus.length === plats.length ? 'environ' : 'au moins'} ${euros(connus.reduce((t, s) => t + s.meal.estimated_cost_eur, 0))}`;
  }
  /** `options` : { ouvrir(soir), remplacer(soir) → Promise, vide(soir) } */
  function semaine(soirs, options) {
    return h('ol.semaine', null, soirs.map((s, i) => {
      const m = s.meal, midi = s.meal_slot === 'lunch';
      const entete = h('p.soir-jour', null, h('b', null, majuscule(nomJour(s.date)) + (midi ? ' midi' : '')), ' ', h('span', null, dateCourte(s.date)));
      if (!m) return h('li.soir.soir-libre', { 'data-rang': String(i) }, entete, h('p.soir-rien', null, s.is_free ? 'Soir libre' : 'Pas encore de dîner'), options.vide && options.vide(s));
      const infos = [m.leftover_id ? 'Restes à réchauffer' : duree(m.total_time_minutes), m.calories_per_serving && `${Math.round(m.calories_per_serving)} kcal`,
        m.estimated_cost_eur ? `${euros(m.estimated_cost_eur)} pour ${s.servings}` : null].filter(Boolean);
      const li = h('li.soir', { 'data-rang': String(i) }, entete,
        h('button.soir-plat', { type: 'button', onclick: () => options.ouvrir(s) },
          photo(m.image_url),
          h('span.soir-titre', null, m.title_fr),
          h('span.soir-infos', null, infos.map((x) => h('span', null, x)))),
        m.accompaniment && h('p.soir-cote', null, 'Avec : ' + (m.accompaniment.name_fr || '').toLowerCase()),
        m.is_cooked ? h('p.soir-cote', null, 'Déjà cuisiné') : options.remplacer && !m.leftover_id && h('button.soir-remplacer', { type: 'button', 'aria-label': `Remplacer ${m.title_fr}`,
          onclick: async (e) => {
            const b = e.currentTarget; b.disabled = true; b.textContent = 'Madeleine cherche…'; li.classList.add('soir-cherche');
            try { await options.remplacer(s); } finally { b.disabled = false; b.textContent = 'Remplacer'; li.classList.remove('soir-cherche'); }
          } }, 'Remplacer'));
      return li;
    }));
  }

  /** Un message bref en bas de l'écran, lu par les lecteurs d'écran. */
  function dire(texte) {
    let zone = document.querySelector('.message-bref');
    if (!zone) { zone = h('div.message-bref', { role: 'status' }); document.body.append(zone); }
    zone.textContent = texte; zone.classList.add('visible');
    clearTimeout(dire.fin); dire.fin = setTimeout(() => zone.classList.remove('visible'), 4500);
  }

  // ---------- les réponses du questionnaire, partagées par les deux pages ----------
  const CUISINES = [
    ['francaise', 'Française', ['francaise']], ['italienne', 'Italienne', ['italienne']], ['japonaise', 'Japonaise', ['japonaise']],
    ['chinoise', 'Chinoise', ['chinoise']], ['indienne', 'Indienne', ['indienne']], ['thailandaise', 'Thaïlandaise', ['thailandaise']],
    ['coreenne', 'Coréenne', ['coreenne']], ['mexicaine', 'Mexicaine', ['mexicaine']],
    ['mediterraneenne', 'Méditerranéenne', ['grecque', 'espagnole', 'portugaise', 'provencale', 'nicoise', 'corse', 'chypriote', 'maltaise']],
    ['moyen_orientale', 'Moyen-Orient', ['libanaise', 'syrienne', 'turque', 'iranienne', 'israelienne', 'palestinienne', 'jordanienne', 'irakienne']],
    ['africaine', 'Africaine', ['marocaine', 'algerienne', 'tunisienne', 'egyptienne', 'ethiopienne', 'senegalaise', 'ivoirienne', 'camerounaise', 'nigeriane', 'ghaneenne', 'congolaise', 'sud-africaine', 'malgache']],
    ['americaine', 'Américaine', ['americaine']],
  ];
  const EQUIPEMENT = ['poele', 'casserole', 'cocotte', 'faitout', 'four', 'micro-ondes', 'mixeur'];
  let references = null;
  /** Les identifiants du serveur, par code. Une allergie introuvable bloque tout : jamais ignorée. */
  async function lireReferences() {
    if (references) return references;
    const noms = ['allergens', 'diets', 'cuisines', 'utensils'];
    const listes = await Promise.all(noms.map((n) => envoyer('GET', '/reference/' + n)));
    references = Object.fromEntries(noms.map((n, i) => [n, Object.fromEntries(listes[i].map((x) => [x.code, x.id]))]));
    return references;
  }
  async function corpsDesReponses(a) {
    const ref = await lireReferences();
    const strict = (table, codes) => codes.map((c) => { if (!table[c]) throw new Erreur(0, 'REFERENCE', 'Une allergie ou un régime n’est pas reconnu par le serveur. Rechargez la page avant de continuer.'); return table[c]; });
    return {
      // null dit « pas de budget » : sans ce champ, le serveur en suppose un de 100 €
      household: { default_servings: a.personnes, max_cook_time_minutes: a.minutes, budget_per_week_eur: a.budget || null },
      utensils: { utensil_ids: EQUIPEMENT.filter((u) => a.four || u !== 'four').map((u) => ref.utensils[u]).filter(Boolean) },
      allergies: { items: strict(ref.allergens, a.allergies).map((id) => ({ allergen_id: id })) },
      diets: { diet_type_ids: strict(ref.diets, a.regimes) },
      cuisines: { cuisine_ids: CUISINES.filter(([c]) => a.cuisines.includes(c)).flatMap(([, , s]) => s).map((s) => ref.cuisines[s]).filter(Boolean) },
    };
  }
  const GARDEE = 'madeleine.semaine';
  const gardee = {
    lire: () => { try { return JSON.parse(sessionStorage.getItem(GARDEE)); } catch { return null; } },
    ecrire: (x) => sessionStorage.setItem(GARDEE, JSON.stringify(x)),
    oublier: () => sessionStorage.removeItem(GARDEE),
  };

  // L'en-tête : « Mon espace » quand une session est ouverte sur cet appareil.
  window.Madeleine = { API, h, vider, mascotte, public: envoyer, compte, session, Erreur, duree, euros, budget, quantite, majuscule, nomJour, dateCourte, dansJours, plusJours,
    photo, fiche, semaine, dire, CUISINES, corpsDesReponses, gardee };
})();
