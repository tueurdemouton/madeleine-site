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

ICI = Path(__file__).parent
DONNEES = json.loads((ICI / 'recettes-catalogue.json').read_text(encoding='utf-8'))
RECETTES = DONNEES['recettes']
# Ordre d'affichage sur l'accueil : variété de plats, de temps et de régimes.
ORDRE = ['hachis-parmentier', 'pates-tomates-roquette', 'veloute-carottes-thym',
         'semoule-pois-chiches-courgettes', 'gratin-pates-haricots-mozzarella', 'omelette-pommes-terre',
         'legumes-racines-rotis']
RECETTES.sort(key=lambda r: ORDRE.index(r['image']))

UNITES = {'g': ('g', 'g'), 'ml': ('ml', 'ml'), 'tsp': ('c. à café', 'c. à café'),
          'clove': ('gousse', 'gousses'), 'sprig': ('brin', 'brins'), 'piece': ('', '')}
# Étiquettes pratiques du vocabulaire du catalogue ; les étiquettes nutritionnelles
# (« léger », « riche en… ») ne sont pas reprises sur le site.
ETIQUETTES = {'familial': 'Familial', 'enfants': 'Apprécié des enfants', 'economique': 'Économique',
              'sans-four': 'Sans four', 'peu-de-vaisselle': 'Peu de vaisselle', 'reconfortant': 'Réconfortant',
              'hiver': 'Hiver', 'vegetarien': 'Végétarien', 'vegan': 'Vegan'}
DIFFICULTE = {'easy': 'Facile', 'medium': 'Intermédiaire', 'hard': 'Difficile'}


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


NAV = [('recettes.html', 'Recettes', 'recettes'), ('fonctionnalites.html', 'Fonctionnalités', 'fonctionnalites'),
       ('magazine.html', 'Magazine', 'magazine')]
# Rubrique de chaque page : le lien correspondant de l'en-tête est marqué.
RUBRIQUE = {'index.html': None, 'recettes.html': 'recettes', 'fonctionnalites.html': 'fonctionnalites',
            'questions.html': None, 'magazine.html': 'magazine', 'article.html': 'magazine'}


def tete(rubrique, page: str, r: str = '') -> str:
    liens = ''
    for href, texte, cle in NAV:
        courant = ' aria-current="page"' if href == page else (' aria-current="true"' if cle == rubrique else '')
        classe = ' class="nav-magazine"' if cle == 'magazine' else ''
        liens += f'<a href="{r}{href}"{classe}{courant}>{texte}</a>'
    return ('<header class="tete"><div class="tete-int">\n'
            f'  <a class="logo" href="{r}index.html"><img src="/images/logo.webp" alt="Madeleine de Goût, accueil" width="738" height="160"></a>\n'
            f'  <nav class="nav" aria-label="Navigation principale">{liens}</nav>\n'
            '  <a class="bouton bouton-petit" href="/telecharger.html">Télécharger l’app</a>\n'
            '</div></header>')


def pied(r: str = '') -> str:
    return ('<footer class="pied"><div class="pied-int">\n'
            '  <div class="pied-marque"><img src="/images/logo.webp" alt="Madeleine de Goût" width="738" height="160" loading="lazy">'
            '<p>L’application qui prépare les dîners de la semaine de toute la famille, et un magazine sur l’alimentation qui cite ses sources.</p></div>\n'
            f'  <nav aria-label="L’application"><p class="pied-titre">L’application</p><a href="{r}fonctionnalites.html">Fonctionnalités</a><a href="{r}recettes.html">Recettes</a><a href="{r}questions.html">Questions</a><a href="/telecharger.html">Télécharger</a></nav>\n'
            f'  <nav aria-label="Le magazine"><p class="pied-titre">Le magazine</p><a href="{r}magazine.html">Dernières parutions</a><a href="/guides/">Guides pratiques</a><a href="/comparatifs/">Comparatifs</a><a href="#">Notre méthode éditoriale</a></nav>\n'
            '  <nav aria-label="Madeleine de Goût"><p class="pied-titre">Madeleine de Goût</p><a href="#">À propos</a><a href="#">Mentions légales</a><a href="/confidentialite.html">Confidentialité</a><a href="mailto:paul@madeleine-de-gout.com">Nous écrire</a></nav>\n'
            '</div></footer>')


def habiller(html: str, rubrique, page: str, r: str = '') -> str:
    html = re.sub(r'<!-- tete -->.*?<!-- /tete -->', lambda m: f'<!-- tete -->{tete(rubrique, page, r)}<!-- /tete -->', html, flags=re.S)
    return re.sub(r'<!-- pied -->.*?<!-- /pied -->', lambda m: f'<!-- pied -->{pied(r)}<!-- /pied -->', html, flags=re.S)


def carte(r: dict, prefixe: str = 'recettes/') -> str:
    t = r['times']
    regime = next((ETIQUETTES[x] for x in r['tags'] if x in ('vegan', 'vegetarien')), '')
    return (f'<li class="recette-carte"><a href="{prefixe}{r["image"]}.html">'
            f'<img src="/images/plats/{r["image"]}-640.webp" srcset="/images/plats/{r["image"]}-320.webp 320w, /images/plats/{r["image"]}-640.webp 640w" '
            f'sizes="(min-width: 64rem) 22rem, (min-width: 48rem) 45vw, 90vw" width="640" height="480" alt="" loading="lazy">'
            f'<span class="recette-titre">{escape(r["title_fr"])}</span>'
            f'<span class="recette-infos"><span>{duree(t["total_minutes"])}</span><span>{r["servings"]} personnes</span>'
            + (f'<span>{regime}</span>' if regime else '') + '</span></a></li>')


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
        f'<li><p>{escape(s["instruction_fr"])}</p>'
        + (f'<span class="etape-info">{s["temperature_c"]} °C</span>' if s.get('temperature_c') else '')
        + (f'<span class="etape-info">{duree(s["timer_minutes"])}</span>' if s.get('timer_minutes') else '')
        + '</li>' for s in sorted(r['steps'], key=lambda s: s['order']))
    etiquettes = ''.join(f'<li>{ETIQUETTES[x]}</li>' for x in r['tags'] if x in ETIQUETTES)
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
    autres = ''.join(carte(x, '') for x in RECETTES if x is not r)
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
        <img src="/images/plats/{r["image"]}-640.webp" srcset="/images/plats/{r["image"]}-320.webp 320w, /images/plats/{r["image"]}-640.webp 640w" sizes="(min-width: 64rem) 34rem, 100vw" width="640" height="480" alt="{escape(r["title_fr"])}, visuel du catalogue" fetchpriority="high">
        <figcaption>Visuel du catalogue Madeleine, généré par IA.</figcaption>
      </figure>
      <div>
        <h1>{escape(r["title_fr"])}</h1>
        <p class="recette-chapo">{escape(r["description_fr"])}</p>
        <dl class="recette-chiffres">
          <div><dt>Temps total</dt><dd>{duree(t["total_minutes"])}</dd></div>
          <div><dt>Préparation</dt><dd>{duree(t["prep_minutes"])}</dd></div>
          <div><dt>Cuisson</dt><dd>{duree(t["cook_minutes"])}</dd></div>
          <div><dt>Pour</dt><dd>{r["servings"]} personnes</dd></div>
          <div><dt>Niveau</dt><dd>{DIFFICULTE.get(r["difficulty"], "")}</dd></div>
        </dl>
        <ul class="etiquettes" role="list">{etiquettes}</ul>
        <aside class="dans-app" aria-label="Dans l’application">
          <p><b>Dans l’application</b>Ajoutez cette recette à votre semaine : les quantités s’adaptent au nombre de convives et les ingrédients rejoignent la liste de courses.</p>
          <a class="bouton" href="/telecharger.html">Télécharger l’app</a>
        </aside>
      </div>
    </div>
    <div class="recette-corps">
      <section class="ingredients" aria-labelledby="ingredients-titre"><h2 id="ingredients-titre">Ingrédients <span>pour {r["servings"]} personnes</span></h2>{ingredients}</section>
      <section class="preparation" aria-labelledby="preparation-titre"><h2 id="preparation-titre">Préparation</h2><ol class="etapes-liste">{etapes}</ol>
        {"<section class='conservation' aria-labelledby='conservation-titre'><h2 id='conservation-titre'>Conservation</h2><ul role='list'>" + "".join(conservation) + "</ul></section>" if conservation else ""}
      </section>
    </div>
  </article>
  <section class="recettes autres-recettes" aria-labelledby="autres-titre">
    <h2 id="autres-titre">D’autres idées pour la semaine</h2>
    <ul role="list" class="recettes-grille">{autres}</ul>
  </section>
</main>
<!-- pied --><!-- /pied -->
</body>
</html>
'''


(ICI / 'recettes').mkdir(exist_ok=True)
for r in RECETTES:
    (ICI / 'recettes' / f'{r["image"]}.html').write_text(habiller(page(r), 'recettes', '', '../'), encoding='utf-8')


def cartes(html: str, recettes: list) -> str:
    grille = '<ul role="list" class="recettes-grille">' + ''.join(carte(r) for r in recettes) + '</ul>'
    return re.sub(r'<!-- recettes:debut -->.*?<!-- recettes:fin -->', lambda m: f'<!-- recettes:debut -->{grille}<!-- recettes:fin -->', html, flags=re.S)


for nom_page, rubrique in RUBRIQUE.items():
    chemin = ICI / nom_page
    html = chemin.read_text(encoding='utf-8')
    if nom_page == 'index.html':
        html = cartes(html, RECETTES[:6])
    elif nom_page == 'recettes.html':
        html = cartes(html, RECETTES)
    chemin.write_text(habiller(html, rubrique, nom_page), encoding='utf-8')
print(f'{len(RECETTES)} fiches recettes, {len(RUBRIQUE)} pages habillées')
