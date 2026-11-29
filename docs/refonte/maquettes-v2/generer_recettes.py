#!/usr/bin/env python3
"""Maquette v2 : une page par recette du catalogue, et les cartes de l'accueil.

Source : recettes-catalogue.json, extrait le 29 novembre 2026 de
Meal-App/data/recipes/generated (les sept recettes dont le site a déjà les visuels,
voir images/plats/README.md). Aucune valeur n'est inventée : temps, portions,
ingrédients, étapes et conservation viennent du catalogue. Les valeurs
nutritionnelles ne sont pas affichées : elles sont calculées dans l'app.

Usage : python3 docs/refonte/maquettes-v2/generer_recettes.py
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
<p class="maquette-bandeau">Maquette v2 · fiche recette. Contenu réel du catalogue de l’application. <a href="../index.html">Retour à l’accueil</a></p>
<header class="tete">
  <a class="logo" href="../index.html"><img src="/images/logo.webp" alt="Madeleine de Goût, accueil" width="738" height="160"></a>
  <nav class="nav" aria-label="Navigation principale"><a href="../index.html#recettes" aria-current="true">Recettes</a><a href="../index.html#comment">Comment ça marche</a><a href="../index.html#fonctionnalites">Fonctionnalités</a><a href="../index.html#questions">Questions</a><a href="../magazine.html" class="nav-magazine">Le magazine</a></nav>
  <a class="bouton bouton-petit" href="/telecharger.html">Télécharger l’app</a>
</header>
<main id="contenu">
  <article class="recette">
    <nav class="ariane" aria-label="Fil d’Ariane"><a href="../index.html">Accueil</a><a href="../index.html#recettes">Recettes</a></nav>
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
<footer class="pied">
  <img src="/images/logo.webp" alt="Madeleine de Goût" width="738" height="160">
  <nav aria-label="Pied de page"><a href="../magazine.html">Le magazine</a><a href="/comparatifs/">Comparatifs</a><a href="#">À propos</a><a href="#">Mentions légales</a><a href="/confidentialite.html">Confidentialité</a></nav>
</footer>
</body>
</html>
'''


(ICI / 'recettes').mkdir(exist_ok=True)
for r in RECETTES:
    (ICI / 'recettes' / f'{r["image"]}.html').write_text(page(r), encoding='utf-8')
# Cartes de l'accueil, entre deux marqueurs
accueil = ICI / 'index.html'
html = accueil.read_text(encoding='utf-8')
cartes = '<ul role="list" class="recettes-grille">' + ''.join(carte(r) for r in RECETTES[:6]) + '</ul>'
html = re.sub(r'<!-- recettes:debut -->.*?<!-- recettes:fin -->', f'<!-- recettes:debut -->{cartes}<!-- recettes:fin -->', html, flags=re.S)
accueil.write_text(html, encoding='utf-8')
print(f'{len(RECETTES)} fiches recettes, {min(6, len(RECETTES))} cartes sur l’accueil')
