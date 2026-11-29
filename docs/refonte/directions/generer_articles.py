#!/usr/bin/env python3
"""Génère la page article de chaque maquette à partir d'un seul contenu.

Le même HTML sémantique sert aux trois directions : seule la feuille de style change,
plus une variante de l'ouverture (« hero »). C'est le principe retenu pour le moteur
éditorial : un contenu structuré, un gabarit, aucun style écrit à la main par article.
Texte rédigé par le compte Claude « alt » à partir des seuls extraits vérifiés de
usine-editoriale/direction-artistique/contenu.json, relu ici.
"""
from html import escape
from pathlib import Path
import re

ICI = Path(__file__).parent

SOURCES = {
    'S1': ('ScienceDaily, communiqué de Cranfield University, 19 novembre 2026.', 'https://www.sciencedaily.com/releases/2026/11/261118073749.htm', 'sciencedaily.com'),
    'S2': ('Torrijos et al., « Mycotoxin contamination in plant-based beverages and meat alternatives », Food Control, 2026. DOI 10.1016/j.foodcont.2025.111910.', 'https://doi.org/10.1016/j.foodcont.2025.111910', 'doi.org'),
    'S3': ('Wikipédia, article « Ergotisme », consulté le 29 novembre 2026.', 'https://fr.wikipedia.org/wiki/Ergotisme', 'fr.wikipedia.org'),
}
ORDRE = list(SOURCES)

ARTICLE = {
    'rubrique': 'Science de l’assiette',
    'type': 'Vulgarisation scientifique',
    'titre': '212 produits végétaux testés : tous contenaient des mycotoxines, sous les seuils de l’UE',
    'chapo': 'Des chercheurs ont analysé 212 substituts de viande et boissons végétales vendus au Royaume-Uni : tous contenaient au moins une mycotoxine, une substance toxique produite par certaines moisissures. Les teneurs restaient sous les valeurs recommandées par l’Union européenne. [S1, S2]',
    'publie': ('2026-11-29', '29 novembre 2026'),
    'maj': ('2026-11-29', '29 novembre 2026'),
    'lecture': '5 minutes',
    'en_bref': [
        'Les 212 produits testés contenaient tous au moins une des 19 mycotoxines recherchées. [S1, S2]',
        'Toutes les teneurs mesurées restaient sous les valeurs recommandées par l’Union européenne. [S1]',
        'Les substituts de viande en contenaient plus que les boissons ; l’étude ne prouve pas qu’ils rendent malade. [S1, S2]',
    ],
    'sections': [
        ('crible', '212 produits passés au crible', [
            'Des chercheurs de l’université de Parme, en Italie, avec la participation de Cranfield University, ont analysé 212 produits d’origine végétale collectés chez plusieurs distributeurs au Royaume-Uni : 92 substituts de viande et 120 boissons végétales. Ils y ont recherché 19 mycotoxines. Résultat : chaque produit en contenait au moins une. [S1, S2]',
        ]),
        ('egalite', 'Substituts de viande et boissons : pas à égalité', [
            'Toutes les mycotoxines ont été trouvées à des concentrations significativement plus élevées dans les substituts de viande que dans les boissons végétales. Certaines y sont presque systématiques : la beauvéricine est présente dans 98,9 % des 92 substituts de viande, l’enniatine A dans 93,5 %. [S2]',
            '@infographie',
            'Pour l’ensemble des produits testés, les teneurs restaient inférieures aux valeurs recommandées par l’Union européenne. Les chercheurs ont donc trouvé des mycotoxines partout, mais en quantités qui ne dépassaient pas les repères européens. [S1, S2]',
        ]),
        ('sante', 'Et pour la santé ? Une question de dose', [
            '@encadre',
            'À une exposition suffisamment élevée, certaines mycotoxines peuvent abîmer le foie et les reins, perturber le système immunitaire et augmenter le risque de cancer. Pour les produits testés, le communiqué se veut mesuré : au vu des teneurs rapportées, en manger de temps en temps a peu de chances de poser problème. [S1]',
            'Une alimentation qui repose fortement, voire exclusivement, sur des produits végétaux pourrait en revanche entraîner une exposition répétée. Le conditionnel compte : c’est une possibilité évoquée par le communiqué, pas un risque mesuré chez des consommateurs. [S1]',
        ]),
        ('limites', 'Ce que l’étude ne dit pas', [
            'Elle ne montre pas que ces produits rendent malade : ses résultats n’établissent pas que les produits testés provoquent les troubles décrits plus haut. Elle ne dit pas non plus que votre boisson est moisie : la présence de mycotoxines ne signifie pas forcément qu’un aliment contient de la moisissure vivante. [S1]',
            '@citation',
            'Les produits ont été collectés au Royaume-Uni ; nos sources ne disent rien de ceux vendus ailleurs. [S2]',
        ]),
        ('histoire', 'Un détour par l’histoire', [
            'Au Moyen Âge, on appelait l’ergotisme le « feu de saint Antoine ». Cette intoxication venait d’alcaloïdes produits par l’ergot du seigle ; dans la région de Cambrai, en 1129, elle a fait 12 000 morts. Elle a disparu grâce au nettoyage moderne des grains. C’est un repère historique, pas une comparaison avec l’étude. [S3]',
        ]),
    ],
    'encadre': ('C’est quoi, une mycotoxine ?', 'Une substance toxique produite par certains champignons, dont les moisissures. Les grains, les légumineuses et les graines peuvent rencontrer de la moisissure au champ ou pendant le stockage. Trouver une mycotoxine dans un aliment ne veut pas forcément dire qu’il contient de la moisissure vivante. [S1]'),
    'citation': ('D’autres études de surveillance devraient être menées pour évaluer les risques potentiels associés à la consommation de produits d’origine végétale.', 'Torrijos et al., Food Control, 2026', 'further monitoring studies should be conducted to assess the potential risks associated with the consumption of plant-based products', 'S2'),
    'infographie': ('Les plus fréquentes dans les substituts de viande', 'Part des 92 substituts de viande où chaque toxine a été détectée', [
        ('Beauvéricine', 98.9), ('Enniatine A', 93.5), ('Alternariol monométhyléther', 85.9), ('Tentoxine', 77.2), ('Alternariol', 75.0)], 'S2'),
    'faq': [
        ('Faut-il arrêter les boissons végétales et les substituts de viande ?', 'Nos sources ne le recommandent pas. Toutes les teneurs mesurées restaient sous les valeurs recommandées par l’Union européenne ; au vu des niveaux rapportés, en manger de temps en temps a peu de chances de poser problème. [S1]'),
        ('Une mycotoxine dans une boisson végétale, cela veut dire qu’elle est moisie ?', 'Pas forcément. Les grains, les légumineuses et les graines peuvent rencontrer de la moisissure au champ ou pendant le stockage ; la présence de mycotoxines ne signifie pas que l’aliment contient de la moisissure vivante. [S1]'),
        ('Pourquoi les chercheurs demandent-ils plus de surveillance ?', 'Les auteurs estiment que d’autres études devraient évaluer les risques potentiels liés aux produits végétaux, notamment pour les personnes qui en consomment beaucoup. [S1, S2]'),
    ],
    'associes': [
        ('/guides/organiser-repas-famille-gouts-differents/', 'Organisation et menus', 'Organiser les repas d’une famille aux goûts différents', '/images/plats/legumes-racines-rotis-320.webp'),
        ('#', 'Cuisine et techniques', 'Batch cooking d’hiver : préparer cinq dîners familiaux', '/images/plats/veloute-carottes-thym-320.webp'),
        ('/comparatifs/madeleine-vs-jow/', 'Comparatifs', 'Madeleine ou Jow : le panier connecté ou le quotidien du foyer ?', '/images/plats/pates-tomates-roquette-320.webp'),
    ],
}

NOMS = {'a-cahier': ('A', 'Le Cahier', 'cahier'), 'b-grand-format': ('B', 'Grand Format', 'grand-format'), 'c-gourmand': ('C', 'Gourmand', 'gourmand')}
LOGO = {'b-grand-format': '../img/logo-creme.webp'}


def notes(texte: str) -> str:
    """Remplace « [S1, S2] » par des appels de note liés à la liste des sources."""
    def appel(m):
        cles = [c.strip() for c in m.group(1).split(',')]
        liens = ''.join(f'<a href="#source-{ORDRE.index(c) + 1}" aria-label="Source {ORDRE.index(c) + 1}">{ORDRE.index(c) + 1}</a>' for c in cles)
        return f'<sup class="appel">{liens}</sup>'
    return re.sub(r'\s*\[((?:S\d(?:,\s*)?)+)\]', appel, escape(texte, quote=False))


def bloc(cle: str) -> str:
    if cle == '@encadre':
        t, txt = ARTICLE['encadre']
        return f'<aside class="encadre" aria-labelledby="encadre-titre"><h3 id="encadre-titre">{escape(t)}</h3><p>{notes(txt)}</p></aside>'
    if cle == '@citation':
        fr, qui, en, s = ARTICLE['citation']
        return (f'<figure class="citation"><blockquote lang="fr"><p>« {escape(fr)} »</p></blockquote>'
                f'<figcaption>{escape(qui)}<span lang="en">Texte original : “{escape(en)}”</span></figcaption></figure>')
    if cle == '@infographie':
        titre, unite, donnees, s = ARTICLE['infographie']
        lignes = ''.join(
            f'<tr><th scope="row">{escape(n)}</th><td><span class="barre" data-valeur="{int(round(v))}"></span><span class="valeur">{str(v).replace(".", ",")} %</span></td></tr>'
            for n, v in donnees)
        return (f'<figure class="infographie"><table><caption><b>{escape(titre)}</b><span>{escape(unite)}</span></caption>'
                f'<thead><tr><th scope="col">Mycotoxine</th><th scope="col">Produits concernés</th></tr></thead><tbody>{lignes}</tbody></table>'
                f'<figcaption>Source : {notes("Torrijos et al., Food Control, 2026 [S2]")}</figcaption></figure>')
    return f'<p>{notes(cle)}</p>'


def page(dossier: str) -> str:
    lettre, nom, css = NOMS[dossier]
    a = ARTICLE
    sommaire = ''.join(f'<li><a href="#{i}">{escape(t)}</a></li>' for i, t, _ in a['sections'])
    corps = ''.join(f'<section aria-labelledby="{i}"><h2 id="{i}">{escape(t)}</h2>{"".join(bloc(p) for p in ps)}</section>' for i, t, ps in a['sections'])
    faq = ''.join(f'<details><summary>{escape(q)}</summary><p>{notes(r)}</p></details>' for q, r in a['faq'])
    sources = ''.join(f'<li id="source-{n + 1}">{escape(SOURCES[k][0])} <a href="{SOURCES[k][1]}">{SOURCES[k][2]}</a></li>' for n, k in enumerate(ORDRE))
    associes = ''.join(f'<li><img src="{img}" width="320" height="240" alt="" loading="lazy"><p class="rubrique">{escape(r)}</p><a href="{u}">{escape(t)}</a></li>' for u, r, t, img in a['associes'])
    bref = ''.join(f'<li>{notes(b)}</li>' for b in a['en_bref'])
    return f'''<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Maquette {lettre}, {nom} : article</title>
  <link rel="stylesheet" href="../commun.css">
  <link rel="stylesheet" href="{css}.css">
  <link rel="stylesheet" href="{css}-article.css">
</head>
<body class="article-page">
<a class="skip-link" href="#contenu">Aller au contenu</a>
<p class="maquette-bandeau">Maquette {lettre} « {nom} » · gabarit vulgarisation scientifique. Contenu réel, sources vérifiées. <a href="index.html">Voir l’accueil</a></p>
<div class="page">
  <header class="tete">
    <a class="logo" href="index.html"><img src="{LOGO.get(dossier, '/images/logo.webp')}" alt="Madeleine de Goût, accueil" width="738" height="160"></a>
    <details class="menu-mobile"><summary>Menu</summary><nav aria-label="Navigation principale (mobile)"><a href="index.html#application">L’application</a><a href="index.html#fonctionnalites">Fonctionnalités</a><a href="index.html#magazine">Le magazine</a><a href="index.html#recettes">Recettes</a><a href="index.html#apropos">À propos</a></nav></details>
    <nav class="nav" aria-label="Navigation principale"><a href="index.html#application">L’application</a><a href="index.html#fonctionnalites">Fonctionnalités</a><a href="index.html#magazine" aria-current="true">Le magazine</a><a href="index.html#recettes">Recettes</a><a href="index.html#apropos">À propos</a></nav>
    <a class="bouton bouton-petit" href="/telecharger.html">Télécharger l’app</a>
  </header>
  <main id="contenu">
    <article class="article">
      <header class="article-tete">
        <nav class="ariane" aria-label="Fil d’Ariane"><a href="index.html">Accueil</a><a href="index.html#magazine">Le magazine</a><a href="#">{escape(a['rubrique'])}</a></nav>
        <p class="article-rubrique"><a href="#">{escape(a['rubrique'])}</a><span>{escape(a['type'])}</span></p>
        <h1>{escape(a['titre'])}</h1>
        <p class="chapo">{notes(a['chapo'])}</p>
        <div class="meta">
          <p class="auteur">Par <a href="#">la rédaction de Madeleine de Goût</a></p>
          <p><time datetime="{a['publie'][0]}">Publié le {a['publie'][1]}</time><time datetime="{a['maj'][0]}">Mis à jour le {a['maj'][1]}</time><span>{a['lecture']} de lecture</span></p>
        </div>
      </header>
      <figure class="article-image">
        <picture><img src="../img/vegetal-large-1088.webp" srcset="../img/vegetal-large-1000.webp 1000w, ../img/vegetal-large-1088.webp 1088w" sizes="(min-width: 75rem) 68rem, 100vw" width="1088" height="652" alt="Un steak végétal coupé en deux, un verre de boisson végétale, des graines de soja, des flocons d’avoine et des amandes sur un linge crème" fetchpriority="high"></picture>
        <figcaption>Substituts de viande et boissons végétales : les deux familles de produits analysées. <span class="credit">Illustration générée par IA, pas une photographie de l’étude.</span></figcaption>
      </figure>
      <div class="article-grille">
        <aside class="article-marge">
          <nav class="sommaire" aria-labelledby="sommaire-titre"><h2 id="sommaire-titre">Dans cet article</h2><ol>{sommaire}<li><a href="#questions">Vos questions</a></li><li><a href="#sources">Sources</a></li></ol></nav>
        </aside>
        <div class="article-corps">
          <section class="en-bref" aria-labelledby="bref-titre"><h2 id="bref-titre">L’essentiel</h2><ul>{bref}</ul></section>
          {corps}
          <aside class="promo" aria-labelledby="promo-titre">
            <img src="/images/mascotte.webp" width="600" height="640" alt="" loading="lazy">
            <div><h2 id="promo-titre">Varier les dîners sans y passer la soirée</h2><p>Madeleine prépare les dîners de la semaine selon les goûts de chaque membre du foyer, puis une liste de courses rangée par rayon.</p><a class="lien" href="/telecharger.html">Découvrir l’application</a></div>
          </aside>
          <section id="questions" class="questions" aria-labelledby="questions-titre"><h2 id="questions-titre">Vos questions</h2>{faq}</section>
          <section id="sources" class="sources" aria-labelledby="sources-titre"><h2 id="sources-titre">Sources</h2><ol>{sources}</ol>
            <p class="methode">Chaque affirmation de cet article renvoie à l’une de ces sources. Texte préparé avec l’aide d’outils d’IA, puis vérifié phrase par phrase. <a href="#">Notre méthode éditoriale</a></p></section>
          <div class="partage" aria-label="Partager cet article"><span>Partager</span><a href="mailto:?subject=Mycotoxines%20dans%20les%20produits%20v%C3%A9g%C3%A9taux">Par e-mail</a><a href="#">WhatsApp</a><a href="#">Copier le lien</a></div>
        </div>
      </div>
    </article>
    <section class="associes" aria-labelledby="associes-titre"><h2 id="associes-titre">À lire aussi</h2><ul role="list">{associes}</ul></section>
    <section class="lettre champ champ-lilas" aria-labelledby="lettre-titre"><img src="/images/mascotte.webp" width="600" height="640" alt="" loading="lazy"><div><h2 id="lettre-titre">La lettre du dimanche</h2><p>Une étude expliquée, une idée de menu et une recette, chaque dimanche. Sans publicité.</p><a class="bouton bouton-clair" href="mailto:paul@madeleine-de-gout.com?subject=Inscription%20%C3%A0%20la%20lettre">S’inscrire par e-mail</a></div></section>
  </main>
  <footer id="apropos" class="pied"><div><img src="{LOGO.get(dossier, '/images/logo.webp')}" alt="Madeleine de Goût" width="738" height="160"><p>Un magazine sur l’alimentation et une application pour organiser les dîners du foyer. Chaque article cite ses sources.</p></div><nav aria-label="Pied de page"><a href="#">À propos</a><a href="#">Notre méthode éditoriale</a><a href="#">Mentions légales</a><a href="/confidentialite.html">Confidentialité</a><a href="#">Flux RSS</a></nav></footer>
</div>
</body>
</html>
'''


for dossier in NOMS:
    if (ICI / dossier).is_dir():
        (ICI / dossier / 'article.html').write_text(page(dossier), encoding='utf-8')
        print('écrit', dossier + '/article.html')
