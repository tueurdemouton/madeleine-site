#!/usr/bin/env python3
"""Maquette v2 : construit les parties communes de toutes les pages.

- L'en-tête et le pied de page, identiques partout (entre <!-- tete --> et <!-- /tete -->,
  <!-- pied --> et <!-- /pied -->), avec le lien de la rubrique en cours marqué aria-current.
- Une page par recette du catalogue, et les cartes de l'accueil et de la page Recettes.

Source : recettes-catalogue.json, extrait le 29 novembre 2026 de
Meal-App/data/recipes/generated (les sept recettes dont le site a déjà les visuels,
voir images/plats/README.md). Aucune valeur n'est inventée : temps, portions,
ingrédients, étapes et conservation viennent du catalogue. Les valeurs
nutritionnelles ne sont pas affichées : elles sont calculées dans l'app.

Usage : python3 docs/refonte/maquettes-v2/construire.py
"""
from html import escape
from pathlib import Path
import json
import re
import sys

ICI = Path(__file__).parent
import os
GABARITS = ICI / 'gabarits'
# Le rendu (pages aux liens relatifs) va dans un dossier de travail ; build_site.py le transforme en site public.
SORTIE = Path(os.environ.get('MADELEINE_SORTIE', ICI / '_rendu'))
SORTIE.mkdir(parents=True, exist_ok=True)
DONNEES = json.loads((ICI / 'recettes-catalogue.json').read_text(encoding='utf-8'))
RECETTES = DONNEES['recettes']
PAR_IMAGE = {r['image']: r for r in RECETTES}
# Accueil : une sélection variée ; la première est montrée en grand.
ACCUEIL = ['lasagnes-bolognaise', 'poulet-a-la-moutarde', 'pates-tomates-roquette', 'chakchouka', 'saumon-aux-poireaux',
           'dal-de-lentilles', 'hachis-parmentier', 'veloute-de-courge-aux-pommes', 'quiche-aux-poireaux']
# Les sept assiettes de l'accueil, une par soir (images détourées dans images/assiettes/).
RONDE = [('Lundi', 'pates-courgettes-ricotta', 'Pâtes à la ricotta'), ('Mardi', 'soupe-de-lentilles-au-potiron', 'Soupe de lentilles'),
         ('Mercredi', 'galette-complete', 'Galette complète'), ('Jeudi', 'bibimbap-au-boeuf', 'Bibimbap au bœuf'),
         ('Vendredi', 'salade-grecque', 'Salade grecque'), ('Samedi', 'moussaka', 'Moussaka'),
         ('Dimanche', 'risotto-aux-champignons', 'Risotto aux champignons')]

UNITES = {'g': ('g', 'g'), 'ml': ('ml', 'ml'), 'tsp': ('c. à café', 'c. à café'),
          'clove': ('gousse', 'gousses'), 'sprig': ('brin', 'brins'), 'piece': ('', ''),
          'slice': ('tranche', 'tranches'), 'fillet': ('filet', 'filets'), 'pinch': ('pincée', 'pincées'),
          'head': ('', ''), 'bunch': ('botte', 'bottes')}
# Étiquettes pratiques du vocabulaire du catalogue ; les étiquettes nutritionnelles
# (« léger », « riche en… ») ne sont pas reprises sur le site.
ETIQUETTES = {'familial': 'Familial', 'enfants': 'Apprécié des enfants', 'economique': 'Économique',
              'sans-four': 'Sans four', 'peu-de-vaisselle': 'Peu de vaisselle', 'reconfortant': 'Réconfortant',
              'hiver': 'Hiver', 'ete': 'Été', 'automne': 'Automne', 'un-seul-plat': 'Un seul plat', 'rapide': 'Rapide',
              'tres-rapide': 'Très rapide', 'anti-gaspi': 'Anti-gaspi', 'a-preparer-la-veille': 'À préparer la veille'}
# Cuisine et type de plat, écrits sur la fiche et repris dans les données structurées (build_site.py).
CUISINES = {'francaise': 'Française', 'italienne': 'Italienne', 'mediterraneenne': 'Méditerranéenne', 'suedoise': 'Suédoise', 'allemande': 'Allemande',
            'coreenne': 'Coréenne', 'indienne': 'Indienne', 'grecque': 'Grecque', 'marocaine': 'Marocaine', 'espagnole': 'Espagnole'}
DIFFICULTE = {'easy': 'Facile', 'medium': 'Intermédiaire', 'hard': 'Difficile'}


# Les recettes montrées à la fin des articles, choisies à la main. Chaque titre dit un lien vrai entre l'article et les plats.
# Un article absent d'ici (publié par l'usine éditoriale) reçoit un choix automatique : voir recettes_liees().
ETUDE = 'mycotoxines-produits-vegetaux'
DINERS = 'Et pour le dîner de cette semaine'
TROP_COURANTS = {'sel', 'eau', 'poivre noir', 'sucre', 'huile d\'olive', 'pain', 'bouillon'}
RECETTES_LIEES = {
    ETUDE: ('Des protéines végétales à cuisiner soi-même', ['dal-de-lentilles', 'semoule-pois-chiches-courgettes']),
    'proteines-du-diner': ('Une protéine animale, une végétale', ['saumon-aux-poireaux', 'lentilles-aux-carottes']),
    'batch-cooking-hiver': ('Deux plats qui se préparent d’avance', ['quiche-aux-poireaux', 'lentilles-aux-carottes']),
    'amphores-etrusques-lattara-vin-remede-antiquite': ('Deux plats cuisinés au vin', ['boeuf-bourguignon', 'tartiflette']),
    'bacterie-kimchi-piege-nanoplastiques-intestin': ('Un dîner coréen, un dîner indien', ['bibimbap-au-boeuf', 'dal-de-lentilles']),
    'curcuma-soulage-il-arthrose-genou-revue-cochrane': ('Le curcuma et les épices, dans l’assiette', ['dal-de-lentilles', 'chakchouka']),
    'films-comestibles-lipides-proteger-fruits-legumes': ('Des légumes à cuisiner avant qu’ils s’abîment', ['ratatouille', 'courgettes-gratinees-mozzarella']),
    'le-sel-rend-il-les-aliments-plus-savoureux': ('Du goût avec le citron et les épices', ['semoule-pois-chiches-courgettes', 'poulet-roti-citron-thym']),
    'pourquoi-ail-noircit-il-chaleur-humidite': ('Deux dîners avec de l’ail', ['gratin-dauphinois', 'chakchouka']),
    'pourquoi-le-lait-tourne-meme-au-frais': ('Une bouteille de lait à finir ?', ['gratin-dauphinois', 'gratin-endives-jambon']),
    'pourquoi-le-piment-brule-recepteur-capsaicine': ('Au piment, ou au paprika', ['bibimbap-au-boeuf', 'chakchouka']),
    'pourquoi-treize-desserts-noel-provence': ('Des dîners aux accents du Sud', ['ratatouille', 'cabillaud-tomate-olives']),
    'que-garantit-vraiment-sigle-aop-etiquette': ('Avec du reblochon ou de la feta, deux fromages AOP', ['tartiflette', 'salade-grecque']),
}
# L'inverse : les articles proposés sous une fiche, seulement quand le sujet donne envie de cuisiner ce plat.
A_LIRE = {
    'saumon-aux-poireaux': ['proteines-du-diner'], 'lentilles-aux-carottes': ['proteines-du-diner', 'batch-cooking-hiver'],
    'quiche-aux-poireaux': ['batch-cooking-hiver'], 'veloute-carottes-thym': ['legumes-de-decembre'], 'legumes-racines-rotis': ['legumes-de-decembre'],
    'boeuf-bourguignon': ['amphores-etrusques-lattara-vin-remede-antiquite'], 'dal-de-lentilles': ['curcuma-soulage-il-arthrose-genou-revue-cochrane'],
    'bibimbap-au-boeuf': ['bacterie-kimchi-piege-nanoplastiques-intestin', 'pourquoi-le-piment-brule-recepteur-capsaicine'],
    'chakchouka': ['pourquoi-le-piment-brule-recepteur-capsaicine'], 'gratin-dauphinois': ['pourquoi-ail-noircit-il-chaleur-humidite'],
    'tartiflette': ['que-garantit-vraiment-sigle-aop-etiquette'], 'salade-grecque': ['que-garantit-vraiment-sigle-aop-etiquette'],
}


def duree(minutes: int) -> str:
    h, m = divmod(int(minutes), 60)
    return f'{h} h {m:02d}' if h and m else (f'{h} h' if h else f'{m} min')


def nombre(q) -> str:
    if q is None:
        return ''
    q = float(q)
    return str(int(q)) if q.is_integer() else str(q).replace('.', ',')


def quantite(i: dict) -> str:
    if i.get('quantity_text_fr'):
        return i['quantity_text_fr']
    if i.get('quantity') is None:
        return ''
    sing, plur = UNITES.get(i.get('unit_code'), ('', ''))
    unite = plur if float(i['quantity']) > 1 else sing
    return f'{nombre(i["quantity"])} {unite}'.strip()


def nom(i: dict) -> str:
    n = i['name_fr_snapshot']
    n = n[0].upper() + n[1:]
    if i.get('preparation_fr'):
        n += f', {i["preparation_fr"]}'
    return n


sys.path.insert(0, str(ICI))
from menus import JOURS, MENUS, PERSONNES, PRIX, PUBLIES, courses, euros, prix, texte, total  # noqa: E402


# Menu principal : des liens vers de vraies pages, toujours visibles et tous du même style. Le seul bouton plein
# de l'en-tête est « Télécharger l'app ».
NAV = [('application.html', 'L’application', 'application'), ('generateur.html', 'Menus', 'menus'), ('recettes.html', 'Recettes', 'recettes'),
       ('comparatifs.html', 'Comparatifs', 'comparatifs'), ('magazine.html', 'Magazine', 'magazine'), ('espace.html', 'Mon espace', 'espace')]
# Rubrique de chaque page : le lien correspondant de l'en-tête est marqué.
RUBRIQUE = {'index.html': None, 'application.html': 'application', 'generateur.html': 'menus', 'espace.html': 'espace', 'recettes.html': 'recettes',
            'questions.html': 'application', 'comparatifs.html': 'comparatifs',
            'magazine.html': 'magazine', 'article.html': 'magazine', 'telecharger.html': None,
            '404.html': None, 'a-propos.html': None, 'methode-editoriale.html': None, 'mentions-legales.html': None}


def mascotte(etat: str, classe: str = '', joie: str = '', ident: str = '') -> str:
    """Madeleine, dessinée et animée par mascotte.js ; sans JavaScript, l'image fixe de la même humeur."""
    return (f'<span class="{("madeleine " + classe).strip()}"><canvas data-mascotte="{etat}"' + (f' data-joie="{joie}"' if joie else '')
            + (f' id="{ident}"' if ident else '') + ' width="257" height="280" aria-hidden="true"></canvas>'
            f'<noscript><img src="/images/madeleine/{etat}.webp" width="514" height="560" alt=""></noscript></span>')


def tete(rubrique, page: str, r: str = '') -> str:
    liens = ''
    for href, texte, cle in NAV:
        courant = ' aria-current="page"' if href == page else (' aria-current="true"' if cle == rubrique else '')
        liens += f'<a href="{r}{href}"{courant}>{texte}</a>'
    return ('<header class="tete"><div class="tete-int">\n'
            f'  <a class="logo" href="{r}index.html"><img src="/images/logo.webp" alt="Madeleine de Goût, accueil" width="738" height="160"></a>\n'
            f'  <nav class="nav" aria-label="Navigation principale">{liens}</nav>\n'
            '  <a class="bouton bouton-petit" href="/telecharger.html">Télécharger l’app</a>\n'
            '</div></header>')


def pied(r: str = '') -> str:
    return ('<footer class="pied"><div class="pied-int">\n'
            '  <div class="pied-marque"><img src="/images/logo.webp" alt="Madeleine de Goût" width="738" height="160" loading="lazy">'
            '<p>Les dîners de la semaine pour toute la famille, et un magazine sur l’alimentation qui cite ses sources.</p></div>\n'
            f'  <nav aria-label="L’application"><p class="pied-titre">L’application</p><a href="{r}application.html">Ce que fait l’application</a><a href="{r}generateur.html">Générateur de menus</a><a href="{r}espace.html">Mon espace</a><a href="{r}recettes.html">Recettes</a><a href="{r}comparatifs.html">Comparatifs</a><a href="{r}questions.html">Questions</a><a href="/telecharger.html">Télécharger</a></nav>\n'
            f'  <nav aria-label="Le magazine"><p class="pied-titre">Le magazine</p><a href="{r}magazine.html">Dernières parutions</a><a href="/guides/">Guides pratiques</a><a href="{r}methode-editoriale.html">Notre méthode éditoriale</a><a href="/comparatifs/methode/">Méthode des comparatifs</a></nav>\n'
            f'  <nav aria-label="Madeleine de Goût"><p class="pied-titre">Madeleine de Goût</p><a href="{r}a-propos.html">À propos</a><a href="{r}mentions-legales.html">Mentions légales</a><a href="/confidentialite.html">Confidentialité</a><a href="mailto:paul@madeleine-de-gout.com">Nous écrire</a></nav>\n'
            '</div></footer>')


# Pages du site actuel qui ont leur version dans la maquette : la maquette ne renvoie jamais vers l'ancien habillage.
CORRESPONDANCES = {'/': 'index.html', '/generateur-de-menus/': 'generateur.html', '/mon-espace/': 'espace.html', '/telecharger.html': 'telecharger.html', '/confidentialite.html': 'confidentialite.html',
                   '/comparatifs/': 'comparatifs.html', '/comparatifs/methode/': 'comparatifs/methode.html',
                   '/guides/': 'guides.html', '/guides/organiser-repas-famille-gouts-differents/': 'guides/organiser-repas-famille-gouts-differents.html'}


def relier(html: str, r: str = '') -> str:
    def remplacer(m):
        chemin, _, ancre = m.group(1).partition('#')
        if chemin in CORRESPONDANCES:
            cible = CORRESPONDANCES[chemin]
        elif re.fullmatch(r'/comparatifs/madeleine-vs-[a-z-]+/', chemin):
            cible = 'comparatifs/' + chemin.strip('/').split('/')[1] + '.html'
        else:
            return m.group(0)
        return f'href="{r}{cible}' + (f'#{ancre}' if ancre else '') + '"'
    return re.sub(r'href="(/[^"]*)"', remplacer, html)


def typographie(html: str) -> str:
    """Espace insécable avant ? ! : ; dans le texte (jamais dans les balises ni les attributs)."""
    return re.sub(r'>([^<]+)<', lambda m: '>' + re.sub(r'(?<=\d) (?=\d{3}\b)', '\u00a0', re.sub(r' ([?!:;])', '\u00a0\\1', m.group(1))) + '<', html)


def habiller(html: str, rubrique, page: str, r: str = '') -> str:
    html = re.sub(r'<!-- tete -->.*?<!-- /tete -->', lambda m: f'<!-- tete -->{tete(rubrique, page, r)}<!-- /tete -->', html, flags=re.S)
    html = re.sub(r'<!-- pied -->.*?<!-- /pied -->', lambda m: f'<!-- pied -->{pied(r)}<!-- /pied -->', html, flags=re.S)
    html = re.sub(r'<!-- mascotte:([a-z]+)(?: #([a-z-]+))?(?: ([a-z -]+?))?(?: \[([a-z]+)\])? -->',
                  lambda m: mascotte(m.group(1), m.group(3) or '', m.group(4) or '', m.group(2) or ''), html)
    return relier(typographie(html), r)


def carte(r: dict, prefixe: str = 'recettes/', tailles: str = '(min-width: 64rem) 18rem, (min-width: 30rem) 45vw, 90vw') -> str:
    t = r['times']
    return (f'<li class="recette-carte"><a href="{prefixe}{r["image"]}.html">'
            f'<img src="/images/plats/{r["image"]}-640.webp" srcset="/images/plats/{r["image"]}-320.webp 320w, /images/plats/{r["image"]}-640.webp 640w" '
            f'sizes="{tailles}" width="640" height="480" alt="" loading="lazy">'
            f'<span class="recette-titre">{escape(r["title_fr"])}</span>'
            f'<span class="recette-infos">{duree(t["total_minutes"])}{", végétarien" if r["vegetarien"] else ""}</span></a></li>')


def elider(texte: str) -> str:
    """« 30 ml de huile » → « 30 ml d’huile » dans les étapes du catalogue."""
    return re.sub(r'\bde (?=(?:huile|eau)\b)', 'd’', texte)


def page(r: dict) -> str:
    t = r['times']
    groupes = {g['group_key']: g['name_fr'] for g in r['ingredient_groups']}
    ingredients = ''
    for cle, titre in sorted(groupes.items(), key=lambda g: next(x['order'] for x in r['ingredient_groups'] if x['group_key'] == g[0])):
        lignes = ''.join(
            f'<li><span class="qte">{escape(quantite(i))}</span><span>{escape(nom(i))}'
            + (' <em>(facultatif)</em>' if i.get('optional') else '')
            + (f'<small>{escape(i["notes_fr"])}</small>' if i.get('notes_fr') else '') + '</span></li>'
            for i in r['ingredients'] if i['group_key'] == cle)
        ingredients += (f'<h3>{escape(titre)}</h3>' if len(groupes) > 1 else '') + f'<ul class="ingredients-liste">{lignes}</ul>'
    etapes = ''.join(
        f'<li><p>{escape(elider(s["instruction_fr"]))}</p>'
        + (f'<span class="etape-info">{s["temperature_c"]} °C</span>' if s.get('temperature_c') else '')
        + (f'<span class="etape-info">{duree(s["timer_minutes"])}</span>' if s.get('timer_minutes') else '')
        + '</li>' for s in sorted(r['steps'], key=lambda s: s['order']))
    etiquettes = f'<li>Cuisine {CUISINES[r["cuisine_code"]].lower()}</li>' + ('<li>Végétarien</li>' if r['vegetarien'] else '') + ''.join(f'<li>{ETIQUETTES[x]}</li>' for x in r['tags'] if x in ETIQUETTES)
    grande = f', /images/plats/{r["image"]}-1200.webp 1200w' if (ICI.parent.parent / 'images' / 'plats' / f'{r["image"]}-1200.webp').exists() else ''
    st, bc = r.get('storage') or {}, r.get('batch_cooking') or {}
    conservation = []
    if st.get('fridge_days'):
        conservation.append(f'<li><b>Au réfrigérateur</b>{st["fridge_days"]} jours</li>')
    if st.get('freezer_friendly') and st.get('freezer_days'):
        conservation.append(f'<li><b>Au congélateur</b>{st["freezer_days"] // 30} mois</li>' if st['freezer_days'] >= 60 else f'<li><b>Au congélateur</b>{st["freezer_days"]} jours</li>')
    if st.get('reheat_instructions_fr'):
        conservation.append(f'<li><b>Pour réchauffer</b>{escape(st["reheat_instructions_fr"])}</li>')
    if bc.get('notes_fr'):
        conservation.append(f'<li><b>À l’avance</b>{escape(bc["notes_fr"])}</li>')
    # Quatre autres idées : d'abord la même cuisine, puis des temps proches, pour relier les fiches entre elles.
    proches = sorted((x for x in RECETTES if x is not r), key=lambda x: (x['cuisine_code'] != r['cuisine_code'], x['vegetarien'] != r['vegetarien'], abs(x['times']['total_minutes'] - t['total_minutes'])))
    autres = ''.join(carte(x, '') for x in proches[:4])
    au_menu = ' et '.join(f'<a href="../menus/{m["slug"]}.html">{escape(m["lien"])}</a>' for m in MENUS if r['image'] in m['plats'])
    lire = ''.join(f'<li><a href="../magazine/{a["slug"]}.html">{a["titre"]}</a></li>' for a in ARTICLES_REDIGES if a['slug'] in A_LIRE.get(r['image'], []))
    return f'''<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(r["title_fr"])} : recette — maquette v2</title>
  <link rel="stylesheet" href="../../directions/commun.css">
  <link rel="stylesheet" href="../polices-v2.css">
  <link rel="stylesheet" href="../app.css">
  <link rel="stylesheet" href="../recette.css">
</head>
<body>
<a class="skip-link" href="#contenu">Aller au contenu</a>
<p class="maquette-bandeau">Maquette v2 · fiche recette. Contenu réel du catalogue de l’application. <a href="../recettes.html">Toutes les recettes</a></p>
<!-- tete --><!-- /tete -->
<main id="contenu">
  <article class="recette">
    <nav class="ariane" aria-label="Fil d’Ariane"><a href="../index.html">Accueil</a><a href="../recettes.html">Recettes</a></nav>
    <div class="recette-tete">
      <figure class="recette-image">
        <img src="/images/plats/{r["image"]}-640.webp" srcset="/images/plats/{r["image"]}-320.webp 320w, /images/plats/{r["image"]}-640.webp 640w{grande}" sizes="(min-width: 64rem) 44rem, 100vw" width="640" height="480" alt="{escape(r["title_fr"])}, prêt à servir" fetchpriority="high">
        <figcaption>Visuel du catalogue Madeleine, généré par IA.</figcaption>
      </figure>
      <div>
        <h1>{escape(r["title_fr"])}</h1>
        <p class="recette-chapo">{escape(r["chapo"])}</p>
        <dl class="recette-chiffres">
          <div><dt>Temps total</dt><dd>{duree(t["total_minutes"])}</dd></div>
          <div><dt>Préparation</dt><dd>{duree(t["prep_minutes"])}</dd></div>
          <div><dt>Cuisson</dt><dd>{duree(t["cook_minutes"])}</dd></div>
          <div><dt>Pour</dt><dd>{r["servings"]} personnes</dd></div>
          <div><dt>Niveau</dt><dd>{DIFFICULTE.get(r["difficulty"], "")}</dd></div>
          <div><dt>Par portion</dt><dd>{r["kcal"]} kcal</dd></div>
        </dl>
        <ul class="etiquettes" role="list">{etiquettes}</ul>
        <aside class="dans-app" aria-label="Composer la semaine">
          <p><b>Et les autres soirs ?</b>Madeleine complète la semaine selon vos goûts et vos allergies, puis écrit la liste de courses.</p>
          <a class="bouton" href="/generateur-de-menus/">Composer ma semaine</a>
        </aside>
      </div>
    </div>
    <div class="recette-corps">
      <section class="ingredients" aria-labelledby="ingredients-titre"><h2 id="ingredients-titre">Ingrédients <span>pour {r["servings"]} personnes</span></h2>{ingredients}</section>
      <section class="preparation" aria-labelledby="preparation-titre"><h2 id="preparation-titre">Préparation</h2><ol class="etapes-liste">{etapes}</ol>
        {"<section class='conservation' aria-labelledby='conservation-titre'><h2 id='conservation-titre'>Conservation</h2><ul role='list'>" + "".join(conservation) + "</ul></section>" if conservation else ""}
        {"<section class='recette-lire' aria-labelledby='lire-titre'><h2 id='lire-titre'>À lire dans le magazine</h2><ul role='list'>" + lire + "</ul></section>" if lire else ""}
        {f"<p class='recette-menus'>Ce plat est au programme de {au_menu}.</p>" if au_menu else ""}<p class="recette-date">Recette publiée le <time datetime="{r["publie"]}">{date_fr(r["publie"])}</time></p>
      </section>
    </div>
  </article>
  <section class="recettes autres-recettes" aria-labelledby="autres-titre">
    <h2 id="autres-titre">Pour les autres soirs</h2>
    <ul role="list" class="recettes-grille">{autres}</ul>
  </section>
</main>
<!-- pied --><!-- /pied -->
</body>
</html>
'''


# ---------- Comparatifs (scripts/comparisons.json) ----------
COMPARATIFS = json.loads((ICI.parent / 'comparisons.json').read_text(encoding='utf-8'))
CATEGORIES = {'box': 'Les box et paniers livrés', 'applications': 'Les applications de menus et de recettes',
              'courses': 'Les listes de courses partagées', 'recettes': 'Les sites et plateformes de recettes'}
VERIFIE = '26 décembre 2026'  # jour où toutes les pages officielles ont été relues
# Les mêmes questions pour tous les services, dans le même ordre : c'est ce qui rend les pages comparables.
CRITERES = [('menu', 'Choisit les plats pour vous', 'Choisit les plats'), ('personnes', 'S’adapte à chaque personne', 'Chaque personne'),
            ('budget', 'Respecte un budget pour la semaine', 'Budget'),
            ('liste', 'Écrit la liste de courses', 'Liste de courses'), ('livraison', 'Livre ou commande les courses', 'Livraison'),
            ('frigo', 'Utilise ce que vous avez déjà', 'Votre frigo'), ('recettes', 'Garde vos propres recettes', 'Vos recettes'),
            ('ordinateur', 'S’utilise aussi sur ordinateur', 'Ordinateur')]
STATUTS = {'oui': 'Oui', 'partiel': 'En partie', 'non': 'Non', 'inutile': 'Pas besoin', 'inconnu': 'Non précisé'}
MADELEINE = {'menu': ('oui', 'Un dîner par soir, et des déjeuners dans l’application. Chaque plat se remplace d’un geste.'),
             'personnes': ('oui', 'Allergies, régimes et goûts de chaque membre du foyer.'),
             'budget': ('oui', 'Vous fixez un montant. Madeleine choisit des plats qui tiennent dedans, et prévient si c’est impossible.'),
             'liste': ('oui', 'Une seule liste, additionnée et rangée par rayon.'),
             'livraison': ('non', 'Vous achetez où vous voulez.'),
             'frigo': ('oui', 'Le frigo et le placard comptent, avec la formule Premium.'),
             'recettes': ('oui', 'Vos recettes s’importent dans l’application, avec la formule Premium.'),
             'ordinateur': ('partiel', 'Menus, recettes et courses sur le web. Le reste est dans l’application.')}
PRIX_MADELEINE = 'Gratuite pour les menus, le budget et la liste de courses. Certaines fonctions, comme le frigo, sont Premium.'
ETAPES_MADELEINE = ['Vous dites qui mange, ce qu’il faut éviter et, si vous voulez, votre budget.', 'Madeleine propose un dîner par soir. Vous changez ce qui ne plaît pas.',
                    'Vous faites les courses avec la liste, dans le magasin de votre choix.']


def statut(cle: str, texte: bool = True) -> str:
    return f'<span class="statut statut-{cle}">' + (STATUTS[cle] if texte else f'<span class="visually-hidden">{STATUTS[cle]}</span>') + '</span>'


def lien_comparatif(c: dict, r: str = '') -> str:
    return f'{r}comparatifs/madeleine-vs-{c["slug"]}.html'


def bloc_comparer(r: str = '') -> str:
    """Accueil et page de l'application : les services rangés par besoin, pas par nom."""
    par_slug = {c['slug']: c for c in COMPARATIFS}
    besoins = [('Vous voulez des menus tout faits', ['jow', 'plassiette', 'mealime']),
               ('Vous voulez être livré', ['hellofresh', 'quitoque', 'les-commis', 'recettes-et-cabas']),
               ('Vous rangez vos recettes', ['marmiton', 'cookidoo', 'paprika', 'samsung-food', 'plan-to-eat']),
               ('Vous partagez une liste', ['bring', 'anylist'])]
    colonnes = ''.join(f'<div><h3>{titre}</h3><ul role="list">' + ''.join(
        f'<li><a href="{lien_comparatif(par_slug[x], r)}">{escape(par_slug[x]["name"])} ou Madeleine</a></li>' for x in slugs) + '</ul></div>' for titre, slugs in besoins)
    return (f'<section class="comparer" aria-labelledby="comparer-titre"><div class="comparer-tete"><h2 id="comparer-titre">Madeleine n’est pas faite pour tout le monde</h2>'
            f'<p>Une box livrée ou un carnet de recettes vous conviendra peut-être mieux. Nous avons comparé {len(COMPARATIFS)} services, et nous disons quand les choisir.</p>'
            f'<a class="lien" href="{r}comparatifs.html">Voir le grand tableau</a></div><div class="comparer-besoins">{colonnes}</div></section>')


def gabarit(titre: str, bandeau: str, corps: str, css: str, r: str = '') -> str:
    feuilles = ''.join(f'\n  <link rel="stylesheet" href="{r}{f}">' for f in ['../directions/commun.css', 'polices-v2.css', 'app.css', *css])
    return f"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{titre}</title>{feuilles}
</head>
<body>
<a class="skip-link" href="#contenu">Aller au contenu</a>
<p class="maquette-bandeau">{bandeau}</p>
<!-- tete --><!-- /tete -->
<main id="contenu">
{corps}
</main>
<!-- pied --><!-- /pied -->
</body>
</html>
"""


def grand_tableau() -> str:
    """Tous les services en lignes, les questions communes en colonnes : on compare d'un coup d'œil."""
    entetes = ''.join(f'<th scope="col">{court}</th>' for _, _, court in CRITERES)
    lignes = ('<tr class="ligne-madeleine"><th scope="row">Madeleine de Goût</th>' + ''.join(f'<td data-colonne="{court}">{statut(MADELEINE[cle][0])}</td>' for cle, _, court in CRITERES) + '</tr>')
    for cat, nom_cat in CATEGORIES.items():
        lignes += f'<tr class="ligne-famille"><th scope="colgroup" colspan="{len(CRITERES) + 1}">{nom_cat}</th></tr>'
        for c in (x for x in COMPARATIFS if x['category'] == cat):
            lignes += (f'<tr><th scope="row"><a href="{lien_comparatif(c)}">{escape(c["nom_colonne"].split(",")[0])}</a></th>'
                       + ''.join(f'<td data-colonne="{court}">{statut(c["tableau"][cle][0])}</td>' for cle, _, court in CRITERES) + '</tr>')
    return ('<div class="grand-tableau"><table><caption class="visually-hidden">Madeleine de Goût et les autres services, question par question</caption>'
            f'<thead><tr><th scope="col">Service</th>{entetes}</tr></thead><tbody>{lignes}</tbody></table></div>')


def page_comparatifs() -> str:
    familles = ''
    aide = {'box': 'Vous choisissez des recettes, les ingrédients arrivent dosés. Le plus simple si vous ne voulez plus faire les courses.',
            'applications': 'Elles aident à décider ou à ranger. La question à se poser : qui choisit les plats, vous ou l’application ?',
            'courses': 'Parfaites quand le menu est déjà décidé et que plusieurs personnes font les courses.',
            'recettes': 'Pour trouver un plat précis, lire des avis ou cuisiner avec un robot.'}
    for cle, nom_cat in CATEGORIES.items():
        items = ''.join(f'<li><a href="{lien_comparatif(c)}"><b>{escape(c["name"])} ou Madeleine</b><span>{escape(c["verdict"])}</span></a></li>' for c in COMPARATIFS if c['category'] == cle)
        familles += (f'<section class="famille" aria-labelledby="cat-{cle}"><div><h2 id="cat-{cle}">{nom_cat}</h2><p>{aide[cle]}</p></div>'
                     f'<ul role="list">{items}</ul></section>')
    return gabarit('Comparatifs', 'Comparatifs', f"""  <header class="page-tete page-tete-madeleine">
    <div><h1>Quelle solution pour vos repas de la semaine ?</h1>
    <p>Box livrée, application de menus, liste partagée ou site de recettes : {len(COMPARATIFS)} services comparés à Madeleine, avec les mêmes huit questions.</p></div>
    <!-- mascotte:thinking -->
  </header>
  <div class="comp-page">
    <section class="besoins" aria-labelledby="besoins-titre"><h2 id="besoins-titre">Qu’est-ce qui vous pèse le plus ?</h2>
      <ul role="list">
        <li><b>Décider quoi manger</b><span>Prenez une application qui choisit les plats, comme Madeleine, Jow ou Plassiette.</span></li>
        <li><b>Tenir un budget</b><span>Prenez une application qui part d’un montant pour la semaine, comme Madeleine, Jow ou Plassiette.</span></li>
        <li><b>Faire les courses</b><span>Prenez une box, ou une application reliée à un supermarché.</span></li>
        <li><b>Accorder tout le monde</b><span>Prenez une application qui connaît chaque personne du foyer.</span></li>
        <li><b>Retrouver vos recettes</b><span>Prenez un carnet de recettes comme Paprika ou Samsung Food.</span></li>
      </ul></section>
    <section aria-labelledby="tableau-titre"><h2 id="tableau-titre">Le grand tableau</h2>
      {grand_tableau()}
      <p class="comp-note">« Non précisé » : les pages officielles que nous avons lues ne le disent pas. La fonction existe peut-être. Vérifié le {VERIFIE}.</p></section>
    {familles}
    <aside class="comp-methode" aria-labelledby="methode-titre"><h2 id="methode-titre">Qui compare ?</h2><p>Nous développons Madeleine de Goût, nous ne sommes donc pas neutres. Pour rester honnêtes, nous citons les pages officielles, nous ne donnons aucune note, et nous disons quand l’autre service convient mieux.</p><a class="lien" href="/comparatifs/methode/">Lire notre méthode</a></aside>
  </div>""", ['comparatif.css'])


def titre_comparatif(c: dict) -> str:
    return c.get('titre', f'{c["name"]} ou Madeleine de Goût ?')


def bloc_alternatives(c: dict) -> str:
    """« Alternative à … » : la réponse par besoin, avec tous les services, pas seulement Madeleine."""
    if 'alternatives' not in c:
        return ''
    par_slug = {x['slug']: x for x in COMPARATIFS}
    lien = lambda s: ('<a class="lien" href="/generateur-de-menus/">Composer une semaine</a>' if s == 'madeleine'
                      else f'<a class="lien" href="{lien_comparatif(par_slug[s], "../")}">{escape(par_slug[s]["name"])} ou Madeleine</a>')
    items = ''.join(f'<li><h3>{escape(besoin)}</h3><p><b>{escape(noms)}.</b> {escape(texte)}</p><p class="alternatives-liens">{"".join(lien(s) for s in slugs)}</p></li>'
                    for besoin, noms, slugs, texte in c['alternatives'])
    return (f'    <section id="alternatives" class="alternatives" aria-labelledby="alternatives-titre"><h2 id="alternatives-titre">Les alternatives à {escape(c["name"])}, selon votre besoin</h2>'
            f'<ul role="list">{items}</ul></section>\n')


def page_comparatif(c: dict) -> str:
    nom_c, colonne = escape(c['name']), escape(c['nom_colonne'])
    source = lambda n: f'<a class="source-ref" href="#source-{n}" aria-label="Source {n}">[{n}]</a>'
    lignes = ''
    for cle, question, _ in CRITERES:
        sa, ta = MADELEINE[cle]
        sb, tb, n = c['tableau'][cle]
        lignes += (f'<tr><th scope="row">{question}</th><td data-colonne="Madeleine de Goût">{statut(sa)}<p>{ta}</p></td>'
                   f'<td data-colonne="{colonne}">{statut(sb)}<p>{escape(tb)} {source(n)}</p></td></tr>')
    lignes += (f'<tr><th scope="row">Prix</th><td data-colonne="Madeleine de Goût"><p>{PRIX_MADELEINE}</p></td>'
               f'<td data-colonne="{colonne}"><p>{escape(c["tableau"]["prix"])} {source(c["tableau"]["prix_source"])}</p></td></tr>')
    puces = lambda cle: '<ul role="list">' + ''.join(f'<li>{escape(x)}</li>' for x in c[cle]) + '</ul>'
    etapes = lambda liste: '<ol>' + ''.join(f'<li>{escape(x)}</li>' for x in liste) + '</ol>'
    faq = ''.join(f'<details><summary>{escape(q)}</summary><p>{escape(rep)}</p></details>' for q, rep in c['faq'])
    sources = ''.join(f'<li id="source-{i}"><a href="{escape(u)}" rel="noopener noreferrer">{escape(t)}</a>, lu le {VERIFIE}.</li>' for i, (t, u) in enumerate(c['sources'], 1))
    memes = [x for x in COMPARATIFS if x is not c and x['category'] == c['category']] + [x for x in COMPARATIFS if x is not c and x['category'] != c['category']]
    autres = ''.join(f'<li><a href="{lien_comparatif(x, "../")}">{escape(x["name"])} ou Madeleine</a></li>' for x in memes[:6])
    titre_choix_autre = 'Allez vers Meals Hub si' if c['slug'] == 'mealime' else f'Choisissez {nom_c} si'
    return gabarit(f'Madeleine ou {c["name"]}', 'Comparatif', f"""  <article class="comparatif">
    <header class="page-tete comp-tete">
      <nav class="ariane" aria-label="Fil d’Ariane"><a href="../index.html">Accueil</a><a href="../comparatifs.html">Comparatifs</a></nav>
      <h1>{escape(titre_comparatif(c))}</h1>
      <p id="reponse" class="comp-verdict">{escape(c['verdict'])}</p>
    </header>
    <section id="choisir" class="duel" aria-labelledby="choisir-titre">
      <h2 id="choisir-titre" class="visually-hidden">Lequel choisir ?</h2>
      <div class="duel-camp duel-madeleine"><!-- mascotte:happy --><h3>Choisissez Madeleine si</h3>{puces('pour_madeleine')}<a class="bouton" href="/generateur-de-menus/">Essayer sans compte</a></div>
      <div class="duel-camp"><p class="duel-nom">{nom_c}<span>{escape(c['type'][0].upper() + c['type'][1:])}</span></p><h3>{titre_choix_autre}</h3>{puces('pour_autre')}<a class="lien" href="{escape(c['sources'][0][1])}" rel="noopener noreferrer">Voir le site officiel</a></div>
    </section>
    <section id="tableau" class="comp-tableau" aria-labelledby="tableau-titre">
      <h2 id="tableau-titre">Ce que fait chaque service</h2>
      <table><caption class="visually-hidden">Madeleine de Goût et {nom_c}, question par question</caption><thead><tr><th scope="col">Est-ce que ça…</th><th scope="col">Madeleine de Goût</th><th scope="col">{colonne}</th></tr></thead><tbody>{lignes}</tbody></table>
      <p class="comp-note">« Non précisé » : la page officielle ne le dit pas, la fonction existe peut-être. Vérifié le {VERIFIE}. Madeleine est encore en bêta.</p>
    </section>
{bloc_alternatives(c)}    <section id="cas-pratique" class="semaine-type" aria-labelledby="cas-titre"><h2 id="cas-titre">Une semaine avec chacun</h2>
      <div><div class="semaine-madeleine"><h3>Avec Madeleine</h3>{etapes(ETAPES_MADELEINE)}</div><div><h3>Avec {"Meals Hub" if c['slug'] == 'mealime' else nom_c}</h3>{etapes(c['etapes'])}</div></div></section>
    <section id="questions" class="questions comp-questions" aria-labelledby="faq-titre"><h2 id="faq-titre">Vos questions</h2>{faq}</section>
    <section id="sources" class="comp-sources" aria-labelledby="sources-titre"><h2 id="sources-titre">Sources</h2><ol>{sources}</ol><p>Nous développons Madeleine de Goût, nous ne sommes donc pas neutres : voici <a href="/comparatifs/methode/">notre méthode</a>. Une erreur ? <a href="mailto:paul@madeleine-de-gout.com">Signalez-la</a>, nous corrigeons.</p></section>
  </article>
  <section class="comp-autres" aria-labelledby="autres-titre"><h2 id="autres-titre">Vous hésitez avec un autre service ?</h2><ul role="list">{autres}</ul></section>""", ['comparatif.css'], '../')


(SORTIE / 'comparatifs').mkdir(exist_ok=True)
(SORTIE / 'comparatifs.html').write_text(page_comparatifs(), encoding='utf-8')
for c in COMPARATIFS:
    (SORTIE / 'comparatifs' / f'madeleine-vs-{c["slug"]}.html').write_text(habiller(page_comparatif(c), 'comparatifs', '', '../'), encoding='utf-8')


# ---------- Magazine : une page d'accueil de magazine et une page par rubrique ----------
# Rubriques tirées de la ligne éditoriale (usine-editoriale/medias/madeleine-de-gout/ligne-editoriale.md).
RUBRIQUES_MAG = [  # (clé, nom, page, description)
    ('science', 'Science de l’assiette', 'magazine/science-de-l-assiette.html', 'Les études sur l’alimentation, expliquées simplement, avec ce qu’elles montrent et ce qu’elles ne disent pas.'),
    ('nutrition', 'Nutrition', 'magazine/nutrition.html', 'Ce que l’on sait des besoins de la famille à table, sans régime ni promesse miracle.'),
    ('saison', 'De saison', 'magazine/de-saison.html', 'Les fruits et légumes du moment, et comment les cuisiner pour toute la famille.'),
    ('organisation', 'Organisation et budget', 'magazine/organisation-et-budget.html', 'Menus de la semaine, courses, restes et petites économies.'),
    ('guides', 'Guides pratiques', 'guides.html', 'Des méthodes pas à pas pour les repas du quotidien.'),
]
NOM_RUBRIQUE = {cle: nom for cle, nom, _, _ in RUBRIQUES_MAG}
PAGE_RUBRIQUE = {cle: page for cle, _, page, _ in RUBRIQUES_MAG}
# Contenus du magazine. « reel » : publié ou prêt ; sinon titre d'exemple du calendrier éditorial, sans lien.
ARTICLES = [
    {'titre': '212 produits végétaux testés : tous contenaient des mycotoxines, sous les seuils de l’UE', 'rubrique': 'science',
     'chapo': 'Des chercheurs ont analysé 92 substituts de viande et 120 boissons végétales. Ce que l’étude montre, et ce qu’elle ne dit pas.',
     'lien': 'article.html', 'image': '../directions/img/vegetal-800.webp', 'l': 800, 'h': 1000, 'date': '29 novembre 2026', 'duree': '5 min de lecture', 'reel': True},
    {'titre': 'Organiser les repas d’une famille aux goûts différents', 'rubrique': 'guides',
     'chapo': 'Une base commune, des soirs pressés anticipés et les petits ajouts à part.',
     'lien': 'guides/organiser-repas-famille-gouts-differents.html', 'image': '/images/plats/legumes-racines-rotis-640.webp', 'l': 640, 'h': 480, 'date': '18 novembre 2026', 'duree': '7 min de lecture', 'reel': True},
    {'titre': 'Batch cooking d’hiver : cinq dîners préparés le dimanche', 'rubrique': 'organisation',
     'chapo': 'Ce qui se prépare à l’avance, ce qui se conserve, et dans quel ordre s’y prendre.', 'image': '/images/plats/veloute-carottes-thym-640.webp', 'l': 640, 'h': 480, 'reel': False},
    {'titre': 'Enfants difficiles à table : ce que disent les études', 'rubrique': 'science',
     'chapo': 'Pourquoi certains enfants refusent les aliments nouveaux, et ce qui aide vraiment.', 'image': '/images/plats/omelette-pommes-terre-640.webp', 'l': 640, 'h': 480, 'reel': False},
    {'titre': 'Les légumes de décembre, du marché à l’assiette', 'rubrique': 'saison',
     'chapo': 'Choux, courges, racines : comment les choisir et les faire aimer.', 'image': '/images/plats/gratin-pates-haricots-mozzarella-640.webp', 'l': 640, 'h': 480, 'reel': False},
    {'titre': 'Les protéines du dîner : de quoi la famille a-t-elle besoin ?', 'rubrique': 'nutrition',
     'chapo': 'Repères officiels, sources végétales et animales, et quantités dans l’assiette.', 'image': '/images/plats/hachis-parmentier-640.webp', 'l': 640, 'h': 480, 'reel': False},
]


# ---------- Articles rédigés (articles_magazine.py), au gabarit article du magazine ----------
from articles_magazine import ARTICLES_REDIGES, CONSULTE  # noqa: E402


def appels(texte: str) -> str:
    """[1] ou [1,2] → renvois vers les sources (texte déjà en HTML de confiance, écrit par nous)."""
    def un(m):
        liens = ''.join(f'<a href="#source-{n}" aria-label="Source {n}">{n}</a>' for n in m.group(1).split(','))
        return f'<sup class="appel">{liens}</sup>'
    return re.sub(r'\[(\d+(?:,\d+)*)\]', un, texte)


MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']


def date_fr(iso: str) -> str:
    a, m, j = (int(x) for x in iso[:10].split('-'))
    return f'{j} {MOIS[m - 1]} {a}'


def bloc_article(b, r: str) -> str:
    genre = b[0]
    if genre == 'citation':  # traduction fidèle, texte original, source
        _, texte, original, source = b
        orig = f'<p class="original" lang="en">« {escape(original)} »</p>' if original else ''
        return f'<blockquote class="citation"><p>{appels(texte)}</p>{orig}<footer>{escape(source)}</footer></blockquote>'
    if genre == 'p':
        return f'<p>{appels(b[1])}</p>'
    if genre in ('ul', 'ol'):
        return f'<{genre} class="liste-article">' + ''.join(f'<li>{appels(x)}</li>' for x in b[1]) + f'</{genre}>'
    if genre == 'encadre':
        return f'<aside class="encadre"><h3>{b[1]}</h3><p>{appels(b[2])}</p></aside>'
    if genre == 'tableau':
        _, titre, note, entetes, lignes = b
        tete = ''.join(f'<th scope="col">{e}</th>' for e in entetes)
        corps = ''.join('<tr>' + f'<th scope="row">{l[0]}</th>' + ''.join(f'<td>{c}</td>' for c in l[1:]) + '</tr>' for l in lignes)
        return (f'<figure class="tableau-article"><table><caption><b>{titre}</b><span>{note}</span></caption>'
                f'<thead><tr>{tete}</tr></thead><tbody>{corps}</tbody></table></figure>')
    if genre == 'recettes':
        par_image = {x['image']: x for x in RECETTES}
        return (f'<aside class="recettes-article"><h3>{b[1]}</h3><ul role="list" class="recettes-grille">'
                + ''.join(carte(par_image[x], f'{r}recettes/') for x in b[2]) + '</ul></aside>')
    raise ValueError(genre)


def recettes_liees(slug: str, sujet: str, r: str) -> str:
    """Deux recettes à la fin de chaque article : choisies à la main (RECETTES_LIEES), sinon celles qui contiennent un
    ingrédient nommé dans le titre, sinon deux recettes du catalogue, toujours les mêmes pour un article donné."""
    titre, choix = RECETTES_LIEES.get(slug, ('', []))
    if not choix:
        mots = set(re.findall(r'\w+', sujet.lower()))
        for ingredient in sorted({i['name_fr_snapshot'].lower() for x in RECETTES for i in x['ingredients']} - TROP_COURANTS):
            avec = [x['image'] for x in RECETTES if any(i['name_fr_snapshot'].lower() == ingredient for i in x['ingredients'])]
            if {ingredient, ingredient + 's'} & mots and len(avec) >= 2:
                titre, choix = f'{ingredient[0].upper()}{ingredient[1:]} : deux idées de dîner', avec[:2]
                break
        else:
            debut = sum(slug.encode()) % len(RECETTES)
            titre, choix = DINERS, [RECETTES[(debut + n) % len(RECETTES)]['image'] for n in (0, len(RECETTES) // 2)]
    return bloc_article(('recettes', titre, choix), r)


def page_article_redige(a: dict) -> str:
    r = '../'
    nom_rub, page_rub = NOM_RUBRIQUE[a['rubrique']], PAGE_RUBRIQUE[a['rubrique']]
    mots = len(re.sub(r'<[^>]+>', ' ', json.dumps(a, ensure_ascii=False)).split())
    duree = max(3, round(mots / 200))
    sommaire = ''.join(f'<li><a href="#{i}">{t}</a></li>' for i, t, _ in a['sections']) + '<li><a href="#questions">Vos questions</a></li><li><a href="#sources">Sources</a></li>'
    sections = ''.join(f'<section aria-labelledby="{i}"><h2 id="{i}">{t}</h2>' + ''.join(bloc_article(b, r) for b in blocs) + '</section>' for i, t, blocs in a['sections'])
    essentiel = ''.join(f'<li>{appels(x)}</li>' for x in a['essentiel'])
    questions = ''.join(f'<details><summary>{q}</summary><p>{appels(rep)}</p></details>' for q, rep in a['questions'])
    consulte = date_fr(a['consulte']) if a.get('consulte') else CONSULTE
    sources = ''.join(f'<li id="source-{i}">{escape(t)}. ' + (f'<a href="{u}" rel="noopener noreferrer">{u.split("//")[1].split("/")[0]}</a>, consulté le {consulte}' if u else 'Consultées le ' + consulte) + '.</li>'
                      for i, (t, u) in enumerate(a['sources'], 1))
    publie = a.get('date', '2026-11-29')
    autres = sorted([x for x in ARTICLES if x['reel'] and x.get('slug') != a['slug']],
                    key=lambda x: (x['rubrique'] != a['rubrique'], -int(x.get('date_iso', '2026-11-29').replace('-', ''))))[:3]
    associes = ''.join(carte_article(x, r) for x in autres)
    titre_promo, texte_promo = a['promo']
    deja = any(b[0] == 'recettes' for _, _, blocs in a['sections'] for b in blocs)
    liees = '' if deja else recettes_liees(a['slug'], a['titre'], r)
    corps = f"""<!-- manchette -->{manchette_compacte(a['rubrique'], r)}<!-- /manchette -->
  <article class="article">
    <header class="article-tete">
      <nav class="ariane" aria-label="Fil d’Ariane"><a href="{r}index.html">Accueil</a><a href="{r}magazine.html">Le magazine</a><a href="{r}{page_rub}">{nom_rub}</a></nav>
      <p class="article-rubrique"><a class="kicker" href="{r}{page_rub}">{nom_rub}</a><span>{a['type']}</span></p>
      <h1>{a['titre']}</h1>
      <p class="chapo">{a['chapo']}</p>
      <div class="meta"><p class="auteur">Par la rédaction de Madeleine de Goût</p><p><time datetime="{publie}">Publié le {date_fr(publie)}</time><span>{duree} minutes de lecture</span></p></div>
    </header>
    <figure class="article-image"><img src="{r}img/{a['image']}-1536.webp" srcset="{r}img/{a['image']}-800.webp 800w, {r}img/{a['image']}-1536.webp 1536w" sizes="(min-width: 75rem) 68rem, 100vw" width="1536" height="1024" alt="{a['alt']}" fetchpriority="high"><figcaption>{a['legende']}{' <span class="credit">Illustration générée par IA.</span>' if a.get('image_ia', True) else ''}</figcaption></figure>
    <div class="article-grille">
      <aside class="article-marge"><nav class="sommaire" aria-labelledby="sommaire-titre"><h2 id="sommaire-titre">Dans cet article</h2><ol>{sommaire}</ol></nav></aside>
      <div class="article-corps">
        <section class="en-bref" aria-labelledby="bref-titre"><h2 id="bref-titre">L’essentiel</h2><ul>{essentiel}</ul></section>
        {sections}
        {liees}
        <aside class="promo" aria-labelledby="promo-titre"><!-- mascotte:happy --><div><h2 id="promo-titre">{titre_promo}</h2><p>{texte_promo}</p><a class="lien" href="{r}generateur.html">Composer mes menus de la semaine</a></div></aside>
        <section id="questions" class="questions" aria-labelledby="questions-titre"><h2 id="questions-titre">Vos questions</h2>{questions}</section>
        <section id="sources" class="sources" aria-labelledby="sources-titre"><h2 id="sources-titre">Sources</h2><ol>{sources}</ol>
          <p class="methode">Chaque affirmation de cet article renvoie à l’une de ces sources ; les conseils de cuisine sans renvoi sont des conseils pratiques. Texte préparé avec l’aide d’outils d’IA, puis vérifié phrase par phrase. <a href="{r}methode-editoriale.html">Notre méthode éditoriale</a></p></section>
      </div>
    </div>
  </article>
  <section class="associes mag-section" aria-labelledby="associes-titre"><div class="mag-section-tete"><h2 id="associes-titre">À lire aussi</h2></div><div class="mag-grille">{associes}</div></section>"""
    return gabarit(f'{a["titre"]} — maquette v2', f'Maquette v2 · article du magazine ({a["type"].lower()}). Rédigé le 29 novembre 2026 à partir de sources officielles citées en bas de page.', corps, ['magazine.css', 'article.css'], r)


# Les articles rédigés remplacent les titres d'exemple de leur rubrique
for a in ARTICLES_REDIGES:
    ARTICLES[:] = [x for x in ARTICLES if x['reel'] or x['rubrique'] != a['rubrique']]
    ARTICLES.append({'titre': a['titre'], 'rubrique': a['rubrique'], 'chapo': a['chapo'], 'slug': a['slug'],
                     'lien': f'magazine/{a["slug"]}.html', 'image': f'img/{a["image"]}-800.webp', 'l': 800, 'h': 533,
                     'date': date_fr(a.get('date', '2026-11-29')), 'date_iso': a.get('date', '2026-11-29'), 'duree': '', 'reel': True})
ARTICLES[:] = [x for x in ARTICLES if x['reel']]
# Les plus récents d'abord (ordre stable pour les articles du même jour : celui de la liste)
ARTICLES.sort(key=lambda x: x.get('date_iso', '2026-11-29'), reverse=True)


def rubriques_nav(actuelle: str | None, r: str = '', courant: str = 'page') -> str:
    """courant='page' sur la page de la rubrique elle-même, 'true' sur un article de la rubrique."""
    liens = ''
    for cle, nom, page, _ in RUBRIQUES_MAG:
        liens += f'<a href="{r}{page}"' + (f' aria-current="{courant}"' if actuelle == cle else '') + f'>{nom}</a>'
    return f'<nav class="mag-rubriques" aria-label="Rubriques du magazine">{liens}</nav>'


def manchette(r: str = '', titre_niveau: str = 'p') -> str:
    return (f'<div class="mag-manchette"><{titre_niveau} class="mag-titre"><a href="{r}magazine.html">Le magazine</a></{titre_niveau}>'
            '<p class="mag-devise">Alimentation, cuisine et science, avec leurs sources</p>'
            f'<p class="mag-date">Dernier article : {ARTICLES[0]["date"]}</p></div>')


def manchette_compacte(rubrique: str, r: str = '') -> str:
    """En-tête du magazine sur les pages d'article : même manchette et mêmes rubriques, en plus petit."""
    return (f'<div class="mag-tete mag-tete-compacte"><div class="mag-manchette"><p class="mag-titre"><a href="{r}magazine.html">Le magazine</a></p>'
            '<p class="mag-devise">Alimentation, cuisine et science, avec leurs sources</p></div>'
            f'{rubriques_nav(rubrique, r, "true")}</div>')


def titre_article(a: dict, r: str, balise: str = 'span', classe: str = 'mag-carte-titre') -> str:
    t = escape(a['titre'])
    return f'<{balise} class="{classe}">' + (f'<a href="{r}{a["lien"]}">{t}</a>' if a['reel'] else t) + f'</{balise}>'


def carte_article(a: dict, r: str = '', titre: str = 'h3') -> str:
    image = f'<img src="{a["image"] if a["image"].startswith("/") else r + a["image"]}" width="{a["l"]}" height="{a["h"]}" alt="" loading="lazy">'
    meta = f'<p class="mag-meta">{" · ".join(x for x in (a["date"], a["duree"]) if x)}</p>' if a['reel'] else '<p class="mag-meta mag-exemple">Titre d’exemple</p>'
    return (f'<article class="mag-carte">{image}<p class="kicker">{NOM_RUBRIQUE[a["rubrique"]]}</p>'
            f'{titre_article(a, r, titre)}<p class="mag-chapo">{escape(a["chapo"])}</p>{meta}</article>')


def page_magazine() -> str:
    une = ARTICLES[0]
    # Images de la une : celles de l'article (800 et 1536 px pour les articles rédigés), sinon celles de l'étude d'origine
    if une['image'].startswith('img/') and une['image'].endswith('-800.webp'):
        srcset_une = f"{une['image']} 800w, {une['image'][:-9]}-1536.webp 1536w"
    else:
        srcset_une = '../directions/img/vegetal-800.webp 800w, ../directions/img/vegetal-1088.webp 1088w'
    meta_une = ' · '.join(x for x in ('Par la rédaction', une['date'], une.get('duree'), 'Illustration générée par IA') if x)
    autres = ARTICLES[1:]
    liste = ''.join(f'<li><p class="kicker">{NOM_RUBRIQUE[a["rubrique"]]}</p>{titre_article(a, "", "h3", "mag-liste-titre")}'
                    + (f'<p class="mag-meta">{a["date"]}</p>' if a['reel'] else '<p class="mag-meta mag-exemple">Titre d’exemple</p>') + '</li>' for a in autres[:4])
    recettes = ''.join(carte(x) for x in RECETTES[:4])
    # Index des rubriques : chaque rubrique, ses titres (hors article à la une) et le lien vers sa page.
    colonnes = ''
    for cle, nom_r, page_r, _ in RUBRIQUES_MAG:
        items = [x for x in ARTICLES[1:] if x['rubrique'] == cle]
        titres = ''.join(f'<li>{titre_article(x, "", "span", "mag-index-titre")}' + ('' if x['reel'] else '<span class="mag-meta mag-exemple">Titre d’exemple</span>') + '</li>' for x in items)
        colonnes += (f'<div class="mag-index-col"><h3><a href="{page_r}">{nom_r}</a></h3>'
                     + (f'<ul role="list">{titres}</ul>' if titres else '<p class="mag-meta">Premiers articles en préparation.</p>') + '</div>')
    sections = (f'<section class="mag-section" aria-labelledby="s-rubriques"><div class="mag-section-tete"><h2 id="s-rubriques">Les rubriques</h2></div>'
                f'<div class="mag-index">{colonnes}</div></section>')
    return gabarit('Maquette v2 : le magazine', 'Maquette v2 · le magazine. L’étude et le guide sont réels ; les autres titres sont des exemples du calendrier éditorial, sans lien.', f"""  <div class="mag-tete">
    {manchette('', 'h1')}
    {rubriques_nav(None)}
  </div>
  <div class="mag-une">
    <article class="mag-principal" aria-labelledby="une-titre">
      <a class="mag-principal-image" href="{une['lien']}" tabindex="-1" aria-hidden="true"><img src="{une['image']}" srcset="{srcset_une}" sizes="(min-width: 64rem) 46rem, 100vw" width="{une['l']}" height="{une['h']}" alt="" fetchpriority="high"></a>
      <p class="kicker">{NOM_RUBRIQUE[une['rubrique']]}</p>
      <h2 id="une-titre" class="mag-principal-titre"><a href="{une['lien']}">{escape(une['titre'])}</a></h2>
      <p class="mag-principal-chapo">{escape(une['chapo'])}</p>
      <p class="mag-meta">{meta_une}</p>
    </article>
    <aside class="mag-recents" aria-labelledby="recents-titre">
      <h2 id="recents-titre" class="mag-filet-titre">Dernières parutions</h2>
      <ol role="list">{liste}</ol>
    </aside>
  </div>
  {sections}
  <section class="mag-section" aria-labelledby="s-recettes"><div class="mag-section-tete"><h2 id="s-recettes">Au menu cette semaine</h2><a class="lien-fleche" href="recettes.html">Toutes les recettes</a></div>
    <ul role="list" class="recettes-grille mag-recettes">{recettes}</ul></section>
  <section class="mag-methode" aria-labelledby="methode-titre">
    <h2 id="methode-titre" class="mag-filet-titre">Notre méthode</h2>
    <ul role="list">
      <li><b>Des sources citées</b>Chaque affirmation vérifiable renvoie à sa source, en bas de l’article.</li>
      <li><b>Une vérification phrase par phrase</b>Les textes sont préparés avec l’aide d’outils d’IA, puis vérifiés et relus avant publication.</li>
      <li><b>Ni publicité ni promesse santé</b>Pas d’aliment miracle ni de régime : des repères, et ce que les études ne disent pas.</li>
    </ul>
  </section>
  <section class="mag-lettre" aria-labelledby="lettre-titre">
    <div><h2 id="lettre-titre">La lettre du dimanche</h2><p>Une étude expliquée, une idée de menu et une recette, chaque dimanche. Sans publicité.</p></div>
    <a class="bouton" href="mailto:paul@madeleine-de-gout.com?subject=Inscription%20%C3%A0%20la%20lettre">S’inscrire par e-mail</a>
  </section>""", ['magazine.css'])


def page_rubrique(cle: str, nom: str, page: str, description: str) -> str:
    r = '../' if '/' in page else ''
    items = [a for a in ARTICLES if a['rubrique'] == cle]
    liste = (f'<div class="mag-grille">{"".join(carte_article(a, r, "h2") for a in items)}</div>' if items else
             '<p class="mag-vide">Les premiers articles de cette rubrique sont en préparation.</p>')
    return gabarit(f'{nom} — le magazine, maquette v2', 'Maquette v2 · page de rubrique du magazine. Les titres sans lien sont des exemples du calendrier éditorial.', f"""  <div class="mag-tete">
    {manchette(r)}
    {rubriques_nav(cle, r)}
  </div>
  <header class="mag-rubrique-tete"><h1>{nom}</h1><p>{description}</p></header>
  <section class="mag-section mag-section-rubrique" aria-label="Articles">{liste}</section>""", ['magazine.css'], r)


# Pages de contenu reprises telles quelles du site actuel (le texte ne change pas),
# placées dans l'habillage de la maquette. Fil d'Ariane recréé, scripts retirés.
# Copies figées des pages du site d'avant la refonte (le site public est réécrit par build_site.py).
COPIES = {'confidentialite.html': 'confidentialite.html', 'comparatifs/methode/index.html': 'methode-comparatifs.html',
          'guides/organiser-repas-famille-gouts-differents/index.html': 'guide-organiser-repas.html'}
# Classes du guide actuel → classes du gabarit article du magazine
GABARIT_ARTICLE = {'guide-hero': 'article-tete', 'eyebrow': 'kicker', 'lead': 'chapo', 'article-meta': 'meta',
                   'guide-layout': 'article-grille', 'guide-sidebar': 'article-marge', 'article-toc': 'sommaire',
                   'article-content': 'article-corps', 'article-answer': 'en-bref', 'article-example': 'encadre',
                   'article-faq': 'questions'}
IMPORTS = [  # (source, destination, titre, rubrique, fil d'Ariane [(texte, lien)])
    ('confidentialite.html', 'confidentialite.html', 'Politique de confidentialité', None, []),
    ('comparatifs/methode/index.html', 'comparatifs/methode.html', 'Notre méthode de comparaison', 'comparatifs', [('Comparatifs', 'comparatifs.html')]),
    ('guides/organiser-repas-famille-gouts-differents/index.html', 'guides/organiser-repas-famille-gouts-differents.html',
     'Organiser les repas d’une famille aux goûts différents', 'magazine', [('Magazine', 'magazine.html'), ('Guides pratiques', 'guides.html')]),
]
for source, dest, titre, rubrique, fil in IMPORTS:
    r = '../' * dest.count('/')
    brut = (ICI / 'importes' / COPIES[source]).read_text(encoding='utf-8')
    contenu = re.search(r'<main[^>]*>(.*)</main>', brut, re.S).group(1)
    contenu = re.sub(r'<nav class="breadcrumbs".*?</nav>', '', contenu, flags=re.S)
    contenu = re.sub(r'<script.*?</script>', '', contenu, flags=re.S)
    contenu = contenu.replace('src="images/', 'src="/images/').replace('srcset="images/', 'srcset="/images/')
    # Liens relatifs du site actuel (par exemple le PDF du guide) : adresse absolue vers le fichier réel
    dossier = '/' + source.removesuffix('index.html')
    contenu = re.sub(r'href="(?!/|#|https?:|mailto:)([^"]+)"', lambda m: f'href="{dossier}{m.group(1)}"', contenu)
    ariane = ''.join(f'<a href="{r}{lien}">{texte}</a>' for texte, lien in [('Accueil', 'index.html'), *fil])
    corps = f'<div class="texte-page"><nav class="ariane" aria-label="Fil d’Ariane">{ariane}</nav>{contenu}</div>'
    if dest.startswith('guides/'):
        # Un guide du magazine : manchette, puis le même gabarit que les articles (article.css)
        for ancien, nouveau in GABARIT_ARTICLE.items():
            contenu = re.sub(r'class="([^"]*)"', lambda m, a=ancien, n=nouveau: 'class="' + ' '.join(n if c == a else c for c in m.group(1).split()) + '"', contenu)
        corps = (f'{manchette_compacte("guides", r)}<div class="article guide-article">'
                 f'<nav class="ariane" aria-label="Fil d’Ariane">{ariane}</nav>{contenu}</div>')
    bandeau = f'Maquette v2 · texte de /{source.removesuffix("index.html")} repris sans changement, dans le nouvel habillage.'
    (SORTIE / dest).parent.mkdir(exist_ok=True)
    feuilles = ['magazine.css', 'article.css', 'guide.css'] if dest.startswith('guides/') else ['texte.css']
    (SORTIE / dest).write_text(habiller(gabarit(f'{titre} — maquette v2', bandeau, corps, feuilles, r), rubrique, '', r), encoding='utf-8')

(SORTIE / 'magazine').mkdir(exist_ok=True)
for a in ARTICLES_REDIGES:
    (SORTIE / 'magazine' / f'{a["slug"]}.html').write_text(habiller(page_article_redige(a), 'magazine', '', '../'), encoding='utf-8')
(SORTIE / 'magazine.html').write_text(page_magazine(), encoding='utf-8')
for cle, nom_rub, chemin_page, description in RUBRIQUES_MAG:
    (SORTIE / chemin_page).write_text(habiller(page_rubrique(cle, nom_rub, chemin_page, description), 'magazine', '', '../' if '/' in chemin_page else ''), encoding='utf-8')



(SORTIE / 'recettes').mkdir(exist_ok=True)
for r in RECETTES:
    (SORTIE / 'recettes' / f'{r["image"]}.html').write_text(habiller(page(r), 'recettes', '', '../'), encoding='utf-8')


def grille(recettes: list, classe: str = 'recettes-grille') -> str:
    return f'<ul role="list" class="{classe}">' + ''.join(carte(r) for r in recettes) + '</ul>'


def ronde() -> str:
    """Les sept dîners autour de Madeleine : une assiette détourée par soir, chacune mène à sa recette."""
    return '<ol class="ronde" role="list">' + ''.join(
        f'<li><a href="recettes/{x}.html"><img src="/images/assiettes/{x}-300.webp" srcset="/images/assiettes/{x}-300.webp 300w, /images/assiettes/{x}-600.webp 600w" '
        f'sizes="(min-width: 64rem) 13rem, 32vw" width="300" height="220" alt=""{" fetchpriority=" + chr(34) + "high" + chr(34) if i < 2 else ""}>'
        f'<span class="ronde-jour">{jour}</span><span class="ronde-plat">{escape(plat)}</span></a></li>' for i, (jour, x, plat) in enumerate(RONDE)) + '</ol>'


def liens_menus(prefixe: str = 'menus/', sauf: str = '') -> str:
    """Les semaines déjà composées : une assiette, le titre et le prix de la semaine."""
    return '<ul role="list" class="menus-liens">' + ''.join(
        f'<li><a href="{prefixe}{m["slug"]}.html"><img src="/images/plats/{m["plats"][m.get("photo", 0)]}-320.webp" width="320" height="240" alt="" loading="lazy">'
        f'<span><b>{escape(m["carte"])}</b>7 dîners pour {PERSONNES}, environ {round(total(m))} €</span></a></li>' for m in MENUS if m['slug'] != sauf) + '</ul>'


def page_menu(m: dict) -> str:
    """Une semaine déjà composée : les sept dîners, la liste de courses, les conseils, d'où viennent les prix."""
    t = lambda x: escape(texte(m, x), quote=False)
    soirs = ''
    for n, (jour, x) in enumerate(zip(JOURS, m['plats'])):
        r = PAR_IMAGE[x]
        soirs += (f'<li class="soir-pret"><h3>{jour}</h3><a href="../recettes/{x}.html"><img src="/images/plats/{x}-640.webp" srcset="/images/plats/{x}-320.webp 320w, /images/plats/{x}-640.webp 640w" '
                  f'sizes="(min-width: 64rem) 18rem, 45vw" width="640" height="480" alt=""{" loading=" + chr(34) + "lazy" + chr(34) if n > 1 else ""}>'
                  f'<span class="soir-pret-titre">{escape(r["title_fr"])}</span></a>'
                  f'<p>{duree(r["times"]["total_minutes"])}{", végétarien" if r["vegetarien"] else ""}<br>environ {euros(prix(x))} €</p></li>')
    rayons = ''.join(f'<section class="rayon"><h3>{escape(rayon)}</h3><ul role="list">' + ''.join(
        f'<li><span>{escape(nom_i)}</span>' + (f'<span class="combien">{q}</span>' if q else '') + '</li>' for nom_i, q in lignes) + '</ul></section>' for rayon, lignes in courses(m))
    points = lambda l: ''.join(f'<li><b>{t(a)}</b> {t(b)}</li>' for a, b in l)
    verifier = (f'<section class="menu-bloc menu-verifier" aria-labelledby="verifier"><h2 id="verifier">Quatre choses à vérifier avant de cuisiner</h2><ul role="list">{points(m["verifier"])}</ul></section>'
                if 'verifier' in m else '')
    echanges = ''.join(carte(PAR_IMAGE[x], '../recettes/').replace('</span></a></li>', f' · environ {euros(prix(x))} €</span></a></li>') for x in m['echanges'])
    questions = ''.join(f'<details><summary>{t(q)}</summary><p>{t(rep)}</p></details>' for q, rep in m['questions'])
    sources = ('<p class="menu-sources">Sources : ' + ' ; '.join(f'<a href="{u}">{escape(n)}</a>' for n, u in m['sources']) + '.</p>') if 'sources' in m else ''
    return gabarit(escape(texte(m, m['titre'])), 'Menu déjà composé', f"""  <header class="page-tete page-tete-madeleine">
    <div><nav class="ariane" aria-label="Fil d’Ariane"><a href="../index.html">Accueil</a><a href="../generateur.html">Menus</a></nav>
    <h1>{t(m['h1'])}</h1>
    <p>{t(m['chapo'])}</p></div>
    <!-- mascotte:happy -->
  </header>
  <section class="menu-bloc" aria-labelledby="semaine">
    <div class="menu-tete"><h2 id="semaine">La semaine, soir par soir</h2>
      <dl class="menu-chiffres"><div><dt>Pour</dt><dd>{PERSONNES} personnes</dd></div><div><dt>Les 7 dîners</dt><dd>environ {round(total(m))} €</dd></div><div><dt>Par portion</dt><dd>{texte(m, '{part}')} €</dd></div></dl></div>
    <ol class="semaine-prete" role="list">{soirs}</ol>
    <p class="menu-note">Prix estimés pour quatre personnes. <a href="#prix">D’où viennent ces prix ?</a></p>
  </section>
  {verifier}
  <section class="menu-bloc" aria-labelledby="courses">
    <div class="menu-tete"><h2 id="courses">La liste de courses</h2><p>Les quantités des sept recettes, additionnées et rangées par rayon.</p></div>
    <div class="rayons">{rayons}</div>
  </section>
  <section class="menu-bloc" aria-labelledby="conseils"><h2 id="conseils">{t(m['conseils_titre'])}</h2><ul role="list" class="menu-conseils">{points(m['conseils'])}</ul></section>
  <section class="recettes" aria-labelledby="echanges"><div class="recettes-tete"><h2 id="echanges">{t(m['echanges_titre'])}</h2><p>{t(m['echanges_texte'])}</p></div>
    <ul role="list" class="recettes-grille">{echanges}</ul>
    <aside class="recettes-app" aria-labelledby="app-titre"><div><h2 id="app-titre">Et avec vos goûts à vous ?</h2><p>Dites qui mange, votre budget et ce qu’il faut éviter. Madeleine compose une autre semaine, gratuitement et sans compte.</p></div>
      <a class="bouton" href="../generateur.html#{m['reglages'].replace('&', '&amp;')}">Composer ma semaine</a></aside></section>
  <section class="menu-bloc menu-prix" aria-labelledby="prix"><h2 id="prix">D’où viennent ces prix ?</h2>
    <p>Ce sont les estimations de l’application, calculées le {date_fr(PRIX['calcule_le'])}. Elles partent de prix relevés en France par les contributeurs d’<a href="https://prices.openfoodfacts.org/">Open Prices (Open Food Facts)</a>, sous licence ODbL.</p>
    <p>Nous comptons la quantité utilisée, pas le paquet entier : votre ticket de caisse sera sans doute plus élevé. Avec les prix bas de ces relevés, la semaine revient à environ {texte(m, '{bas}')} € ; avec les prix hauts, à environ {texte(m, '{haut}')} €.</p></section>
  <section class="questions" aria-labelledby="faq-titre"><h2 id="faq-titre">Vos questions</h2>{questions}{sources}</section>
  <section class="menu-bloc" aria-labelledby="autres"><h2 id="autres">D’autres semaines déjà composées</h2>{liens_menus('', m['slug'])}
    <p class="menu-note">Page publiée le <time datetime="{PUBLIES}">{date_fr(PUBLIES)}</time>. Visuels du catalogue Madeleine, générés par IA.</p></section>""", ['web.css', 'menus.css'], '../')


(SORTIE / 'menus').mkdir(exist_ok=True)
for m in MENUS:
    (SORTIE / 'menus' / f'{m["slug"]}.html').write_text(habiller(page_menu(m), 'menus', '', '../'), encoding='utf-8')


def familles_recettes() -> str:
    """La page Recettes : chaque plat une seule fois, dans la famille où on le cherche."""
    vege = [r for r in RECETTES if r['vegetarien']]
    vite = [r for r in RECETTES if not r['vegetarien'] and r['times']['total_minutes'] <= 45]
    long = [r for r in RECETTES if not r['vegetarien'] and r['times']['total_minutes'] > 45]
    blocs = [('rapides', 'Prêts en 45 minutes ou moins', 'Pour les soirs où l’on rentre tard.', vite), ('vegetariens', 'Sans viande ni poisson', 'Des dîners végétariens qui tiennent au corps.', vege),
             ('mijotes', 'Gratins, plats mijotés et classiques', 'Un peu plus de temps, souvent au four ou sur le feu, sans rester à côté.', long)]
    sommaire = '<nav class="recettes-sommaire" aria-label="Familles de recettes">' + ''.join(f'<a href="#{i}">{t}</a>' for i, t, _, _ in blocs) + '</nav>'
    return sommaire + ''.join(f'<section class="recettes-famille" aria-labelledby="{i}"><h2 id="{i}">{t}</h2><p>{d}</p>{grille(sorted(l, key=lambda r: r["times"]["total_minutes"]))}</section>' for i, t, d, l in blocs)


for nom_page, rubrique in RUBRIQUE.items():
    chemin = SORTIE / nom_page
    # Les gabarits priment ; seules les pages sans gabarit (magazine, comparatifs) viennent du rendu.
    html = (GABARITS / nom_page if (GABARITS / nom_page).exists() else chemin).read_text(encoding='utf-8')
    if nom_page == 'index.html':
        html = html.replace('<!-- ronde -->', ronde()).replace('<!-- recettes -->', grille([PAR_IMAGE[x] for x in ACCUEIL], 'recettes-une'))
    elif nom_page == 'generateur.html':
        html = html.replace('<!-- recettes -->', grille([PAR_IMAGE[x] for x in ACCUEIL[1:5]])).replace('<!-- menus -->', liens_menus())
    elif nom_page == 'recettes.html':
        html = html.replace('<!-- recettes -->', familles_recettes()).replace('<!-- menus -->', liens_menus())
    if nom_page == 'article.html':
        html = html.replace('<!-- recettes-liees -->', recettes_liees(ETUDE, '', ''))
        html = re.sub(r'<!-- manchette -->.*?<!-- /manchette -->', lambda m: f'<!-- manchette -->{manchette_compacte("science")}<!-- /manchette -->', html, flags=re.S)
    vitrine = '<div class="mag-grille">' + ''.join(carte_article(x) for x in ARTICLES[:3]) + '</div>'
    html = re.sub(r'<!-- vitrine:debut -->.*?<!-- vitrine:fin -->', lambda m: f'<!-- vitrine:debut -->{vitrine}<!-- vitrine:fin -->', html, flags=re.S)
    html = re.sub(r'<!-- comparer:debut -->.*?<!-- comparer:fin -->', lambda m: f'<!-- comparer:debut -->{bloc_comparer()}<!-- comparer:fin -->', html, flags=re.S)
    chemin.write_text(habiller(html, rubrique, nom_page), encoding='utf-8')
print(f'{len(RECETTES)} fiches recettes, {len(COMPARATIFS)} comparatifs, {len(IMPORTS)} pages reprises, {len(RUBRIQUE)} pages habillées')
