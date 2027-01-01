#!/usr/bin/env python3
"""Construit le site public de madeleine-de-gout.com.

1. scripts/site/construire.py rend toutes les pages (liens relatifs) dans un dossier de travail ;
2. ce script les transforme en pages publiques : adresses définitives, en-tête complet
   (CSP, URL canonique, aperçu de partage, données structurées protégées par empreinte),
   une seule feuille de style (site.css) et le flux Atom du magazine.

Le résultat est reproductible : la CI relance ce script et vérifie que rien ne change.
Usage : python3 scripts/build_site.py
"""
from __future__ import annotations

import base64
import hashlib
import html
import json
import os
import posixpath
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / 'scripts' / 'site'
ORIGIN = 'https://madeleine-de-gout.com'
VERSION = '20270102'
NOM = 'Madeleine de Goût'
PARTAGE = ORIGIN + '/images/partage.png'
API = 'https://api.madeleine-de-gout.com'
PHOTOS = 'https://nbg1.your-objectstorage.com'  # stockage des photos de recettes de l'application

sys.path.insert(0, str(SITE))
from articles_magazine import ARTICLES_REDIGES  # noqa: E402
import menus  # noqa: E402

COMPARATIFS = json.loads((ROOT / 'scripts' / 'comparisons.json').read_text(encoding='utf-8'))
CATALOGUE = json.loads((SITE / 'recettes-catalogue.json').read_text(encoding='utf-8'))
RECETTES = CATALOGUE['recettes']
VERIFIE = '2026-12-26'  # jour où les pages officielles des comparatifs ont toutes été relues (voir construire.py)
COMPARATIFS_PUBLIES = '2026-11-20'
PUBLIE = '2026-11-29'
ETUDE = 'mycotoxines-produits-vegetaux'


# ---------- Adresses : page rendue → page publique ----------
def adresse(rendu: str) -> str | None:
    """Chemin d'une page rendue (relatif au dossier de travail) → URL publique (chemin)."""
    fixes = {'index.html': '/', 'application.html': '/application/', 'questions.html': '/application/questions/',
             'recettes.html': '/recettes/', 'comparatifs.html': '/comparatifs/', 'magazine.html': '/magazine/',
             'generateur.html': '/generateur-de-menus/', 'espace.html': '/mon-espace/',
             'article.html': f'/magazine/{ETUDE}/', 'guides.html': '/guides/', 'telecharger.html': '/telecharger.html',
             'confidentialite.html': '/confidentialite.html', 'a-propos.html': '/a-propos/',
             '404.html': '/404.html', 'methode-editoriale.html': '/a-propos/methode-editoriale/', 'mentions-legales.html': '/mentions-legales/'}
    if rendu in fixes:
        return fixes[rendu]
    if menu := re.fullmatch(r'menus/([a-z0-9-]+)\.html', rendu):
        return f'/generateur-de-menus/{menu.group(1)}/'
    m = re.fullmatch(r'(recettes|comparatifs|magazine|guides)/([a-z0-9-]+)\.html', rendu)
    return f'/{m.group(1)}/{m.group(2)}/' if m else None


def fichier(url: str) -> Path:
    return ROOT / (url.strip('/') + '/index.html' if url.endswith('/') else url.lstrip('/')) if url != '/' else ROOT / 'index.html'


def reecrire_lien(valeur: str, rendu: str) -> str:
    if valeur.startswith(('http:', 'https:', 'mailto:', '#', '/', 'data:')):
        return valeur
    chemin, _, ancre = valeur.partition('#')
    cible = posixpath.normpath(posixpath.join(posixpath.dirname(rendu), chemin))
    nom = posixpath.basename(cible)
    if 'directions/img/' in cible:
        url = f'/images/magazine/{nom}'
    elif cible.startswith('img/iphone/'):
        url = f'/images/application/iphone/{nom}'
    elif cible.startswith('img/'):
        url = f'/images/magazine/{nom}'
    else:
        url = adresse(cible)
        if url is None:
            raise ValueError(f'{rendu} : lien sans destination publique « {valeur} »')
    return url + (f'#{ancre}' if ancre else '')


def reecrire(html_page: str, rendu: str) -> str:
    def attribut(m):
        nom, valeur = m.group(1), m.group(2)
        if nom == 'srcset':
            valeur = ', '.join(' '.join([reecrire_lien(morceau.split()[0], rendu), *morceau.split()[1:]]) for morceau in valeur.split(','))
        else:
            valeur = reecrire_lien(valeur, rendu)
        return f'{nom}="{valeur}"'
    return re.sub(r'\b(href|src|srcset)="([^"]*)"', attribut, html_page)


# ---------- Données structurées ----------
ORGANISATION = {'@type': 'Organization', '@id': ORIGIN + '/#organisation', 'name': NOM, 'url': ORIGIN + '/',
                'logo': {'@type': 'ImageObject', 'url': ORIGIN + '/images/icon-512.png', 'width': 512, 'height': 512}, 'email': 'paul@madeleine-de-gout.com'}
EDITEUR = {'@id': ORIGIN + '/#organisation'}


def fil(*etapes: tuple[str, str]) -> dict:
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i, 'name': nom, 'item': ORIGIN + url} for i, (nom, url) in enumerate(etapes, 1)]}


def article(url: str, titre: str, description: str, image: str, publie: str, modifie: str, citations: list[str]) -> dict:
    donnees = {'@type': 'Article', '@id': ORIGIN + url + '#article', 'headline': titre, 'description': description,
               'mainEntityOfPage': ORIGIN + url, 'inLanguage': 'fr-FR', 'datePublished': publie, 'dateModified': modifie,
               'image': image, 'author': {'@type': 'Organization', 'name': f'La rédaction de {NOM}', 'url': ORIGIN + '/a-propos/'},
               'publisher': EDITEUR}
    if citations:
        donnees['citation'] = citations
    return donnees


def faq(questions: list[tuple[str, str]]) -> dict:
    return {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': r}} for q, r in questions]}


def titre_court(titre: str) -> str:
    """Au-delà de 65 signes, les moteurs coupent : on retire alors le nom du site, qu'ils affichent déjà à part."""
    return titre if len(titre) <= 65 else re.sub(r' — Madeleine(?: de Goût)?$', '', titre)


def description_courte(texte: str, maximum: int = 160) -> str:
    """Les phrases entières qui tiennent dans `maximum` signes ; à défaut, la première coupée à un mot."""
    if len(texte) <= maximum:
        return texte
    garde = ''
    for phrase in re.split(r'(?<=[.!?]) +(?=[A-ZÀ-Ý0-9«])', texte):
        if len(garde) + len(phrase) + 1 > maximum:
            break
        garde = f'{garde} {phrase}'.strip()
    return garde if len(garde) >= 60 else texte[:maximum - 1].rsplit(' ', 1)[0].rstrip(' ,;:(') + '…'


def liste(nom: str, url: str, description: str, elements: list[tuple[str, str]]) -> dict:
    return {'@type': 'CollectionPage', '@id': ORIGIN + url, 'name': nom, 'description': description, 'url': ORIGIN + url,
            'inLanguage': 'fr-FR', 'mainEntity': {'@type': 'ItemList', 'numberOfItems': len(elements), 'itemListElement': [
                {'@type': 'ListItem', 'position': i, 'name': n, 'url': ORIGIN + u} for i, (n, u) in enumerate(elements, 1)]}}


def duree_iso(minutes: int) -> str:
    h, m = divmod(int(minutes), 60)
    return 'PT' + (f'{h}H' if h else '') + (f'{m}M' if m or not h else '')


UNITES = {'g': ('g', 'g'), 'ml': ('ml', 'ml'), 'tsp': ('c. à café', 'c. à café'),
          'clove': ('gousse', 'gousses'), 'sprig': ('brin', 'brins'), 'piece': ('', ''),
          'slice': ('tranche', 'tranches'), 'fillet': ('filet', 'filets'), 'pinch': ('pincée', 'pincées'),
          'head': ('', ''), 'bunch': ('botte', 'bottes')}


def quantite(i: dict) -> str:
    """Mêmes libellés que la fiche recette de construire.py."""
    if i.get('quantity_text_fr'):
        return i['quantity_text_fr']
    if i.get('quantity') is None:
        return ''
    q = float(i['quantity'])
    texte = str(int(q)) if q.is_integer() else str(q).replace('.', ',')
    sing, plur = UNITES.get(i.get('unit_code'), ('', ''))
    return f'{texte} {plur if q > 1 else sing}'.strip()


def nom_ingredient(i: dict) -> str:
    n = i['name_fr_snapshot']
    n = n[0].upper() + n[1:]
    return n + (f', {i["preparation_fr"]}' if i.get('preparation_fr') else '')


def image_recette(r: dict) -> tuple[str, int, int]:
    """La plus grande photo disponible (1200 px pour les nouvelles fiches, 640 px pour les sept premières)."""
    large = (ROOT / 'images' / 'plats' / f'{r["image"]}-1200.webp').exists()
    return (f'{ORIGIN}/images/plats/{r["image"]}-1200.webp', 1200, 900) if large else (f'{ORIGIN}/images/plats/{r["image"]}-640.webp', 640, 480)


def duree_texte(minutes: int) -> str:
    h, m = divmod(int(minutes), 60)
    return f'{h} h {m:02d}' if h and m else f'{h} h' if h else f'{m} min'


# Mêmes libellés que la fiche : la cuisine, le type de plat et les étiquettes visibles (jamais « léger » ou « riche en… »).
CUISINES = {'francaise': 'Française', 'italienne': 'Italienne', 'mediterraneenne': 'Méditerranéenne', 'suedoise': 'Suédoise', 'allemande': 'Allemande',
            'coreenne': 'Coréenne', 'indienne': 'Indienne', 'grecque': 'Grecque', 'marocaine': 'Marocaine', 'espagnole': 'Espagnole'}
CATEGORIES = {'plat-principal': 'Plat principal', 'soupe': 'Soupe', 'salade': 'Salade', 'accompagnement': 'Accompagnement'}


def etiquettes_visibles(page_html: str) -> list[str]:
    """Les étiquettes écrites sur la fiche, sans la cuisine (elle a son propre champ)."""
    bloc = re.search(r'<ul class="etiquettes" role="list">(.*?)</ul>', page_html, re.S).group(1)
    return [html.unescape(x) for x in re.findall(r'<li>(.*?)</li>', bloc) if not x.startswith('Cuisine ')]


ETIQUETTES: dict[str, list[str]] = {}


def recette_schema(r: dict, url: str) -> dict:
    ingredients = [' '.join(x for x in (quantite(i), nom_ingredient(i)) if x) for i in r['ingredients']]
    elider = lambda t: re.sub(r'\bde (?=(?:huile|eau)\b)', 'd’', t)
    etapes = [{'@type': 'HowToStep', 'position': s['order'], 'text': elider(s['instruction_fr'])} for s in sorted(r['steps'], key=lambda s: s['order'])]
    t = r['times']
    donnees = {'@type': 'Recipe', '@id': ORIGIN + url + '#recette', 'name': r['title_fr'], 'description': r['chapo'],
               'image': [image_recette(r)[0]], 'author': EDITEUR, 'inLanguage': 'fr-FR', 'recipeCategory': CATEGORIES[r['category_code']],
               'recipeCuisine': CUISINES[r['cuisine_code']], 'keywords': ', '.join(ETIQUETTES[r['image']]),
               'datePublished': r['publie'], 'dateModified': CATALOGUE['extrait_le'],
               'prepTime': duree_iso(t['prep_minutes']), 'cookTime': duree_iso(t['cook_minutes']), 'totalTime': duree_iso(t['total_minutes']),
               'recipeYield': f'{r["servings"]} personnes', 'recipeIngredient': ingredients, 'recipeInstructions': etapes,
               'nutrition': {'@type': 'NutritionInformation', 'calories': f'{r["kcal"]} kcal', 'servingSize': 'une portion'},
               'mainEntityOfPage': ORIGIN + url}
    if r['vegetarien']:
        donnees['suitableForDiet'] = 'https://schema.org/VegetarianDiet'
    return donnees


# ---------- Métadonnées de chaque page publique ----------
def metadonnees() -> dict[str, dict]:
    m: dict[str, dict] = {}

    def page(url, titre, description, graphe, **autres):
        titre, description = titre_court(titre), description_courte(description)
        m[url] = {'titre': titre, 'description': description, 'graphe': graphe, **autres}

    appli = {'@type': 'MobileApplication', '@id': ORIGIN + '/#application', 'name': NOM, 'operatingSystem': 'Android, iOS', 'applicationCategory': 'LifestyleApplication',
             'url': ORIGIN + '/telecharger.html', 'publisher': EDITEUR, 'inLanguage': 'fr-FR',
             'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'EUR'},
             'featureList': 'Menus de la semaine, budget de la semaine, liste de courses par rayon, allergies et régimes par personne, recettes'}
    page('/', 'Menu de la semaine et liste de courses — Madeleine de Goût',
         'Madeleine compose les dîners selon les goûts, les allergies et le budget du foyer, puis fait la liste de courses. À essayer en une minute, sans compte.',
         [ORGANISATION, {'@type': 'WebSite', '@id': ORIGIN + '/#site', 'url': ORIGIN + '/', 'name': NOM, 'inLanguage': 'fr-FR', 'publisher': EDITEUR}, appli], scripts=['tian.js'])
    page('/generateur-de-menus/', 'Générateur de menus de la semaine, gratuit — Madeleine de Goût',
         'Composez un menu de la semaine en une minute : personnes, temps, budget, allergies, régimes. Un dîner par soir et sa recette, gratuit et sans compte.',
         [{'@type': 'WebApplication', '@id': ORIGIN + '/generateur-de-menus/#outil', 'name': 'Générateur de menus de la semaine', 'url': ORIGIN + '/generateur-de-menus/',
           'applicationCategory': 'LifestyleApplication', 'operatingSystem': 'Tout navigateur récent', 'inLanguage': 'fr-FR', 'publisher': EDITEUR,
           'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'EUR'}},
          fil(('Accueil', '/'), ('Générateur de menus', '/generateur-de-menus/')), faq(QUESTIONS_GENERATEUR)], scripts=['web.js', 'generateur.js'], api=True)
    for menu in menus.MENUS:
        url, titre, desc = f'/generateur-de-menus/{menu["slug"]}/', menus.texte(menu, menu['titre']), menus.texte(menu, menu['description'])
        image, l, h = image_recette(menus.RECETTES[menu['plats'][menu['photo']]])
        plats = [(f'{jour} : {menus.RECETTES[x]["title_fr"]}', f'/recettes/{x}/') for jour, x in zip(menus.JOURS, menu['plats'])]
        page(url, titre, desc, [{**liste(menus.texte(menu, menu['h1']), url, desc, plats), 'datePublished': menus.PUBLIES, 'dateModified': menus.PUBLIES, 'publisher': EDITEUR},
                                fil(('Accueil', '/'), ('Menus', '/generateur-de-menus/'), (menu['carte'], url)),
                                faq([(menus.texte(menu, q), menus.texte(menu, r)) for q, r in menu['questions']])],
             image=image, image_alt=menus.RECETTES[menu['plats'][menu['photo']]]['title_fr'], image_taille=(l, h))
    page('/mon-espace/', 'Mon espace : menus, recettes et courses en ligne — Madeleine de Goût',
         'Connectez-vous pour retrouver votre semaine, les recettes et la liste de courses sur ordinateur, avec le même compte que dans l’application Madeleine.',
         [fil(('Accueil', '/'), ('Mon espace', '/mon-espace/'))], scripts=['web.js', 'espace.js'], api=True)
    page('/application/', 'L’application Madeleine de Goût : menus, courses et frigo',
         'Les menus de la semaine selon les goûts, les allergies et le budget du foyer, la liste de courses par rayon, le frigo. Ce qui est gratuit ou Premium.',
         [appli, fil(('Accueil', '/'), ('L’application', '/application/'))])
    page('/application/questions/', 'Questions sur l’application Madeleine de Goût',
         'Peut-on fixer un budget, changer un repas, quelle différence avec une box, que deviennent vos données : les réponses sur l’application Madeleine.',
         [fil(('Accueil', '/'), ('L’application', '/application/'), ('Questions', '/application/questions/')), faq(QUESTIONS)])
    page('/telecharger.html', 'Tester Madeleine de Goût — Android et iPhone',
         'Installez la bêta de Madeleine de Goût sur Android ou rejoignez les tests sur iPhone avec TestFlight. Les étapes pour commencer sont ici.',
         [fil(('Accueil', '/'), ('Télécharger', '/telecharger.html'))], scripts=['download.js'])
    page('/confidentialite.html', 'Politique de confidentialité — Madeleine de Goût',
         'Quelles données Madeleine de Goût collecte, pourquoi, combien de temps, et comment les supprimer.', [])
    page('/a-propos/', 'À propos de Madeleine de Goût', 'Madeleine de Goût : une application qui prépare les dîners de la semaine en famille, et un magazine sur l’alimentation qui cite ses sources.',
         [ORGANISATION, {'@type': 'AboutPage', 'url': ORIGIN + '/a-propos/', 'name': 'À propos de Madeleine de Goût', 'about': EDITEUR}])
    page('/a-propos/methode-editoriale/', 'Notre méthode éditoriale — Madeleine de Goût',
         'Sources citées pour chaque affirmation, usage de l’intelligence artificielle, ce que nous ne publions pas et comment signaler une erreur.',
         [fil(('Accueil', '/'), ('À propos', '/a-propos/'), ('Méthode éditoriale', '/a-propos/methode-editoriale/'))])
    page('/404.html', 'Page introuvable — Madeleine de Goût', 'Cette page n’existe pas ou a changé d’adresse. Retrouvez les menus, les recettes et le magazine de Madeleine de Goût.', [], introuvable=True)
    page('/mentions-legales/', 'Mentions légales — Madeleine de Goût', 'Éditeur, directeur de la publication, hébergement du site et de l’application, données personnelles et contenus.', [])

    # Recettes
    rec = [(r['title_fr'], f'/recettes/{r["image"]}/') for r in RECETTES]
    page('/recettes/', 'Idées de repas du soir : recettes faciles en famille — Madeleine',
         f'{len(RECETTES)} idées de dîner pour la semaine : plats prêts en 45 minutes, recettes végétariennes, gratins et plats mijotés, avec quantités, étapes et calories.',
         [liste('Recettes de dîners', '/recettes/', 'Des recettes du soir du catalogue de Madeleine de Goût.', rec), fil(('Accueil', '/'), ('Recettes', '/recettes/'))])
    for r in RECETTES:
        url = f'/recettes/{r["image"]}/'
        t = r['times']['total_minutes']
        image, l, h = image_recette(r)
        # La description : la phrase du plat, puis le temps et les portions, sans dépasser ce que les moteurs affichent.
        faits = f'Prêt en {duree_texte(t)}, pour {r["servings"]} personnes.'
        page(url, f'{r["title_fr"]} : recette en {duree_texte(t)} — Madeleine', f'{r["chapo"]} {faits}',
             [recette_schema(r, url), fil(('Accueil', '/'), ('Recettes', '/recettes/'), (r['title_fr'], url))],
             image=image, image_alt=r['title_fr'], image_taille=(l, h), type='article', dates=(r['publie'], CATALOGUE['extrait_le']))

    # Comparatifs
    elements = [(f'{c["name"]} ou Madeleine de Goût', f'/comparatifs/madeleine-vs-{c["slug"]}/') for c in COMPARATIFS]
    titre_hub = 'Comparatif 2026 : applications de menus, box repas, listes de courses'
    desc_hub = f'Jow, Plassiette, HelloFresh, Marmiton, Cookidoo : {len(COMPARATIFS)} services comparés avec les mêmes huit questions, budget compris, sources à l’appui.'
    hub = liste(titre_hub, '/comparatifs/', desc_hub, elements)
    hub['dateModified'] = VERIFIE
    page('/comparatifs/', titre_hub, desc_hub, [hub, fil(('Accueil', '/'), ('Comparatifs', '/comparatifs/'))])
    alternatives = {'jow', 'marmiton', 'hellofresh', 'cookidoo', 'mealime', 'quitoque'}  # recherches « alternative à … »
    for c in COMPARATIFS:
        url, publie = f'/comparatifs/madeleine-vs-{c["slug"]}/', c.get('publie', COMPARATIFS_PUBLIES)
        titre = ('Mealime a fermé : une alternative en français, Madeleine de Goût' if c['slug'] == 'mealime'
                 else f'Alternative à {c["name"]} : comparatif 2026 avec Madeleine' if c['slug'] in alternatives
                 else f'{c["name"]} ou Madeleine de Goût : lequel choisir en 2026 ?')
        page(url, titre, c['description'],
             [article(url, c.get('titre', f'{c["name"]} ou Madeleine de Goût ?'), c['description'], PARTAGE, publie, VERIFIE, [u for _, u in c['sources']]),
              fil(('Accueil', '/'), ('Comparatifs', '/comparatifs/'), (f'{c["name"]} ou Madeleine', url)), faq(c['faq'])],
             type='article', dates=(publie, VERIFIE))
    desc_m = 'Huit questions communes, des sources officielles, aucune note, et les limites dites clairement : comment nous comparons Madeleine aux autres services.'
    page('/comparatifs/methode/', 'Comment nous comparons les applications et box repas — Madeleine', desc_m,
         [article('/comparatifs/methode/', 'Comparer avec soin, vous laisser choisir', desc_m, PARTAGE, COMPARATIFS_PUBLIES, VERIFIE, []),
          fil(('Accueil', '/'), ('Comparatifs', '/comparatifs/'), ('Notre méthode', '/comparatifs/methode/'))], type='article', dates=(COMPARATIFS_PUBLIES, VERIFIE))

    # Magazine
    articles = [(a['titre'], f'/magazine/{a["slug"]}/') for a in ARTICLES_REDIGES]
    tous = [('212 produits végétaux testés : tous contenaient des mycotoxines, sous les seuils de l’UE', f'/magazine/{ETUDE}/'), *articles,
            ('Organiser les repas d’une famille aux goûts différents', '/guides/organiser-repas-famille-gouts-differents/')]
    page('/magazine/', 'Le magazine de Madeleine de Goût : alimentation, cuisine et science',
         'Études sur l’alimentation expliquées, repères de nutrition, légumes de saison et guides pratiques pour les repas en famille. Chaque article cite ses sources.',
         [liste('Le magazine de Madeleine de Goût', '/magazine/', 'Les articles du magazine.', tous)])
    rubriques = {'science-de-l-assiette': ('Science de l’assiette', 'Les études sur l’alimentation, expliquées avec ce qu’elles montrent et ce qu’elles ne disent pas.', [tous[0]]),
                 'nutrition': ('Nutrition', 'Repères de nutrition pour la famille à table, sans régime ni promesse miracle, avec leurs sources officielles.', [articles[0]]),
                 'de-saison': ('De saison', 'Les fruits et légumes du moment, ce que disent les chiffres de saisonnalité et comment les cuisiner en famille.', [articles[1]]),
                 'organisation-et-budget': ('Organisation et budget', 'Menus de la semaine, batch cooking, conservation, courses et restes : des méthodes pour s’organiser.', [articles[2]])}
    for slug, (nom_r, desc, items) in rubriques.items():
        url = f'/magazine/{slug}/'
        page(url, f'{nom_r} — le magazine de Madeleine de Goût', desc,
             [liste(nom_r, url, desc, items), fil(('Accueil', '/'), ('Le magazine', '/magazine/'), (nom_r, url))])
    page('/guides/', 'Guides pour organiser les repas en famille — Madeleine de Goût',
         'Des méthodes concrètes pour organiser les repas en famille, composer une semaine qui plaît à chacun et préparer les courses. Les guides de Madeleine de Goût.',
         [liste('Guides pratiques', '/guides/', 'Les guides de Madeleine de Goût.', [tous[-1]]), fil(('Accueil', '/'), ('Le magazine', '/magazine/'), ('Guides pratiques', '/guides/'))])
    # L'étude
    url = f'/magazine/{ETUDE}/'
    desc = 'Des chercheurs ont analysé 92 substituts de viande et 120 boissons végétales : tous contenaient au moins une mycotoxine, sous les valeurs de l’UE. Ce que l’étude montre et ne dit pas.'
    page(url, '212 produits végétaux testés : tous contenaient des mycotoxines — Madeleine de Goût', desc,
         [article(url, '212 produits végétaux testés : tous contenaient des mycotoxines, sous les seuils de l’UE', desc,
                  ORIGIN + '/images/magazine/vegetal-large-1088.webp', PUBLIE, PUBLIE,
                  ['https://www.sciencedaily.com/releases/2026/11/261118073749.htm', 'https://doi.org/10.1016/j.foodcont.2025.111910', 'https://fr.wikipedia.org/wiki/Ergotisme']),
          fil(('Accueil', '/'), ('Le magazine', '/magazine/'), ('Science de l’assiette', '/magazine/science-de-l-assiette/'))],
         type='article', image=ORIGIN + '/images/magazine/vegetal-large-1088.webp', dates=(PUBLIE, PUBLIE))
    for a in ARTICLES_REDIGES:
        url = f'/magazine/{a["slug"]}/'
        cle = {'science': 'science-de-l-assiette', 'nutrition': 'nutrition', 'saison': 'de-saison', 'organisation': 'organisation-et-budget'}.get(a['rubrique'])
        nom_r, rub_url = (rubriques[cle][0], f'/magazine/{cle}/') if cle else ('Guides pratiques', '/guides/')
        image = f'{ORIGIN}/images/magazine/{a["image"]}-1536.webp'
        date = a.get('date', PUBLIE)
        graphe = [article(url, a['titre'], a['chapo'], image, date, date, [u for _, u in a['sources'] if u]),
                  fil(('Accueil', '/'), ('Le magazine', '/magazine/'), (nom_r, rub_url))]
        page(url, f'{a["titre"]} — Madeleine de Goût', a['chapo'], graphe, type='article', image=image, dates=(date, date))
    # Le guide : données de la page d'avant la refonte, reprises telles quelles
    ancien = (SITE / 'importes' / 'guide-organiser-repas.html').read_text(encoding='utf-8')
    graphe_guide = [g for bloc in re.findall(r'<script type="application/ld\+json">(.*?)</script>', ancien, re.S) for g in json.loads(bloc)['@graph']]
    graphe_guide.append(fil(('Accueil', '/'), ('Le magazine', '/magazine/'), ('Guides pratiques', '/guides/'),
                            ('Les goûts de la famille', '/guides/organiser-repas-famille-gouts-differents/')))
    page('/guides/organiser-repas-famille-gouts-differents/', 'Organiser les repas en famille malgré les goûts différents',
         'Une méthode en 5 étapes pour organiser les repas d’une famille aux goûts différents : menu commun, adaptations simples et semaine d’exemple à imprimer.',
         graphe_guide, type='article', dates=('2026-11-18', '2026-11-18'))
    return m


def questions_de(page_html: str) -> list[tuple[str, str]]:
    sortie = []
    for q, r in re.findall(r'<details><summary>(.*?)</summary><p>(.*?)</p></details>', page_html, re.S):
        texte = lambda x: ' '.join(html.unescape(re.sub(r'<[^>]+>', '', x)).split())
        sortie.append((texte(q), texte(r)))
    return sortie


QUESTIONS: list[tuple[str, str]] = []
QUESTIONS_GENERATEUR: list[tuple[str, str]] = []


# ---------- En-tête de page ----------
def tete(url: str, meta: dict, animee: bool) -> str:
    graphe = meta['graphe']
    # mascotte.js d'abord (les autres scripts s'en servent), sur toute page où Madeleine est dessinée
    scripts = (['mascotte.js'] if animee else []) + meta.get('scripts', [])
    donnees = ''
    empreintes = []
    if graphe:
        donnees = json.dumps({'@context': 'https://schema.org', '@graph': graphe}, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
        empreintes.append("'sha256-" + base64.b64encode(hashlib.sha256(donnees.encode()).digest()).decode() + "'")
    script_src = ' '.join((["'self'"] if scripts else []) + empreintes) or "'none'"
    csp = (f"default-src 'none'; script-src {script_src}; script-src-attr 'none'; style-src 'self'; style-src-attr 'none'; font-src 'self'; "
           f"img-src 'self'{f' {API} {PHOTOS}' if meta.get('api') else ''}; connect-src {API if meta.get('api') else "'none'"}; object-src 'none'; base-uri 'none'; form-action 'none'; frame-src 'none'; upgrade-insecure-requests")
    e = lambda x: html.escape(x, quote=True)
    canon = ORIGIN + url
    type_og = meta.get('type', 'website')
    lignes = [
        '<meta charset="utf-8">',
        f'<meta http-equiv="Content-Security-Policy" content="{csp}">',
        '<meta name="referrer" content="no-referrer">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        '<meta name="theme-color" content="#D9CCF7">',
        f'<title>{e(meta["titre"])}</title>',
        f'<meta name="description" content="{e(meta["description"])}">',
        f'<link rel="canonical" href="{canon}">',
        f'<meta property="og:type" content="{type_og}">',
        '<meta property="og:locale" content="fr_FR">',
        f'<meta property="og:title" content="{e(meta["titre"])}">',
        f'<meta property="og:description" content="{e(meta["description"])}">',
        f'<meta property="og:url" content="{canon}">',
        f'<meta property="og:site_name" content="{NOM}">',
        f'<meta property="og:image" content="{meta.get("image", PARTAGE)}">',
        f'<meta property="og:image:alt" content="{e(meta.get("image_alt", "Madeleine de Goût : les menus de la semaine en famille"))}">',
        '<meta name="twitter:card" content="summary_large_image">',
    ]
    taille = meta.get('image_taille') or ((1200, 630) if 'image' not in meta else None)
    if taille:
        lignes.append(f'<meta property="og:image:width" content="{taille[0]}"><meta property="og:image:height" content="{taille[1]}">')
    if 'dates' in meta:
        lignes.append(f'<meta property="article:published_time" content="{meta["dates"][0]}"><meta property="article:modified_time" content="{meta["dates"][1]}">')
    lignes += [
        '<link rel="icon" href="/favicon.ico" sizes="48x48">',
        '<link rel="icon" type="image/png" sizes="192x192" href="/images/icon-192.png">',
        '<link rel="apple-touch-icon" href="/apple-touch-icon.png">',
        '<link rel="alternate" type="application/atom+xml" title="Le magazine de Madeleine de Goût" href="/magazine/flux.xml">',
        '<link rel="preload" href="/fonts/dmsans.woff2" as="font" type="font/woff2" crossorigin>',
        f'<link rel="stylesheet" href="/site.css?v={VERSION}">',
    ]
    if url == '/':  # le titre est la première chose visible : sa police arrive avec la page, sans saut
        lignes.insert(-1, '<link rel="preload" href="/fonts/dmserifdisplay.woff2" as="font" type="font/woff2" crossorigin>')
    lignes += [f'<script src="/{s}?v={VERSION}" defer></script>' for s in scripts]
    if meta.get('introuvable'):  # servie pour toute adresse inconnue : ni référencée, ni partagée
        lignes = [x for x in lignes if 'rel="canonical"' not in x and 'og:url' not in x] + ['<meta name="robots" content="noindex">']
    if donnees:
        lignes.append(f'<script type="application/ld+json">{donnees}</script>')
    return '<!doctype html>\n<html lang="fr">\n<head>\n  ' + '\n  '.join(lignes) + '\n</head>\n'


def corps(rendu_html: str) -> str:
    b = rendu_html[rendu_html.index('<body'):rendu_html.rindex('</body>') + len('</body>')]
    b = re.sub(r'\s*<p class="maquette-bandeau">.*?</p>', '', b, flags=re.S)
    b = re.sub(r'<!-- /?[a-z:]+ -->', '', b)
    return b + '\n</html>\n'


# ---------- Feuille de style unique ----------
CSS = ['commun.css', 'polices-v2.css', 'app.css', 'magazine.css', 'article.css', 'guide.css', 'comparatif.css', 'recette.css', 'telecharger.css', 'texte.css', 'web.css', 'menus.css', 'tian.css']


def feuille() -> str:
    morceaux = []
    for nom in CSS:
        css = (SITE / 'css' / nom).read_text(encoding='utf-8')
        if nom == 'commun.css':
            css = re.sub(r'@font-face \{[^}]*\}\n?', '', css)  # Fraunces et Nunito ne sont plus utilisées
            css = re.sub(r'\.maquette-bandeau[^{]*\{[^}]*\}\n?', '', css)
        css = css.replace('url("polices/', 'url("/fonts/')
        morceaux.append(f'/* ---- {nom} ---- */\n{css.strip()}\n')
    morceaux.append('/* ---- site public ---- */\n.installation.recommended { box-shadow: inset 0 0 0 3px var(--lavande-encre); }\n'
                    '.partage-lien { display: flex; flex-wrap: wrap; gap: .6rem; align-items: center; }\n'
                    '.partage-lien .lien-a-partager { flex: 1 1 16rem; min-height: 3rem; border: 0; color: var(--chocolat); }\n'
                    '.partage-lien .bouton { background: var(--chocolat); }\n'
                    '.texte-sans-ariane { margin-top: 1.5rem; }\n')
    return '/* Feuille de style unique du site, assemblée par scripts/build_site.py depuis scripts/site/css/. */\n' + '\n'.join(morceaux)


# ---------- Flux Atom du magazine ----------
def flux() -> str:
    entrees = [(f'/magazine/{ETUDE}/', '212 produits végétaux testés : tous contenaient des mycotoxines, sous les seuils de l’UE', PUBLIE,
                'Des chercheurs ont analysé 92 substituts de viande et 120 boissons végétales. Ce que l’étude montre, et ce qu’elle ne dit pas.')]
    entrees += [(f'/magazine/{a["slug"]}/', a['titre'], a.get('date', PUBLIE), a['chapo']) for a in ARTICLES_REDIGES]
    entrees.sort(key=lambda e: e[2], reverse=True)
    entrees.append(('/guides/organiser-repas-famille-gouts-differents/', 'Organiser les repas d’une famille aux goûts différents', '2026-11-18',
                    'Une base commune, des soirs pressés anticipés et les petits ajouts à part.'))
    e = lambda x: html.escape(x, quote=False)
    items = ''.join(f'''  <entry>
    <title>{e(t)}</title>
    <link href="{ORIGIN}{u}"/>
    <id>{ORIGIN}{u}</id>
    <updated>{d}T08:00:00+01:00</updated>
    <summary>{e(s)}</summary>
  </entry>
''' for u, t, d, s in entrees)
    return f'''<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="fr">
  <title>Le magazine de Madeleine de Goût</title>
  <subtitle>Alimentation, cuisine et science, avec leurs sources</subtitle>
  <link href="{ORIGIN}/magazine/"/>
  <link rel="self" href="{ORIGIN}/magazine/flux.xml"/>
  <id>{ORIGIN}/magazine/</id>
  <updated>{max(d for _, _, d, _ in entrees)}T08:00:00+01:00</updated>
  <author><name>La rédaction de Madeleine de Goût</name></author>
{items}</feed>
'''


def build() -> None:
    with tempfile.TemporaryDirectory() as travail:
        subprocess.run([sys.executable, str(SITE / 'construire.py')], check=True, env={**os.environ, 'MADELEINE_SORTIE': travail}, stdout=subprocess.DEVNULL)
        rendus = sorted(p.relative_to(travail).as_posix() for p in Path(travail).rglob('*.html'))
        QUESTIONS[:] = questions_de((Path(travail) / 'questions.html').read_text(encoding='utf-8'))
        QUESTIONS_GENERATEUR[:] = questions_de((Path(travail) / 'generateur.html').read_text(encoding='utf-8'))
        ETIQUETTES.update({r['image']: etiquettes_visibles((Path(travail) / 'recettes' / f'{r["image"]}.html').read_text(encoding='utf-8')) for r in RECETTES})
        meta = metadonnees()
        ecrites = []
        for rendu in rendus:
            url = adresse(rendu)
            if url is None:
                raise ValueError(f'page rendue sans adresse publique : {rendu}')
            if url not in meta:
                raise ValueError(f'métadonnées manquantes pour {url}')
            contenu = reecrire(corps((Path(travail) / rendu).read_text(encoding='utf-8')), rendu)
            page_html = tete(url, meta[url], 'data-mascotte=' in contenu or bool(meta[url].get('api'))) + contenu
            cible = fichier(url)
            cible.parent.mkdir(parents=True, exist_ok=True)
            cible.write_text(page_html, encoding='utf-8')
            ecrites.append(url)
        manquantes = set(meta) - set(ecrites)
        if manquantes:
            raise ValueError(f'métadonnées sans page : {sorted(manquantes)}')
    # Aucune page publique ne doit survivre sans source : une page retirée doit l'être aussi du dépôt
    # (ou recevoir une redirection décidée explicitement).
    publiques = {p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*.html')
                 if not any(x.startswith('.') or x in {'docs', 'scripts', 'preview'} for x in p.relative_to(ROOT).parts)}
    orphelines = publiques - {fichier(u).relative_to(ROOT).as_posix() for u in ecrites}
    if orphelines:
        raise ValueError(f'pages publiques sans source dans le générateur : {sorted(orphelines)}')
    (ROOT / 'site.css').write_text(feuille(), encoding='utf-8')
    (ROOT / 'magazine' / 'flux.xml').write_text(flux(), encoding='utf-8')
    print(f'{len(ecrites)} pages publiques, site.css et magazine/flux.xml écrits.')


if __name__ == '__main__':
    build()
