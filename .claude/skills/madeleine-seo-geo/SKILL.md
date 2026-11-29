---
name: madeleine-seo-geo
description: Référencement (SEO) et compréhension par les moteurs de réponse et assistants IA (GEO) pour madeleine-de-gout.com — métadonnées, URL canoniques, données structurées Schema.org protégées par CSP, sitemap, maillage interne, conservation des URL indexées. À charger pour toute nouvelle page, tout changement d'URL ou de structure, et avant chaque publication d'article.
---

# SEO et GEO — Madeleine de Goût

Ce qui existe déjà et marche, à préserver : `docs/seo-editorial.md`, `README.md` (section Référencement), et `scripts/check_site.py`, qui vérifie tout ce qui suit.

## Règles par page

- `<html lang="fr">`, un seul `h1`, des titres sans saut de niveau.
- `<title>` **unique** (60 caractères conseillés, format « Sujet précis — Madeleine de Goût ») et `meta description` **unique** (150 caractères au maximum, une phrase qui répond).
- `link rel="canonical"` = URL absolue exacte de la page (`https://madeleine-de-gout.com/…/`, avec la barre finale pour les dossiers).
- Open Graph : `og:title`, `og:description`, `og:url` (= canonique), `og:image` (1200×630, propre au contenu quand c'est possible) et `og:image:alt`.
- Aucun `noindex`, `nofollow` ni `noimageindex` : le contrôle échoue si l'un d'eux est présent.

## Données structurées (JSON-LD)

- Un bloc `<script type="application/ld+json">` avec `@context: https://schema.org` et un `@graph`.
- **Chaque bloc doit être autorisé dans la CSP par son empreinte** : `'sha256-…'` dans `script-src`. La calculer sur le contenu exact du bloc. Les générateurs Python le font ; à la main, utiliser la même fonction que `check_site.py`.
- Types utilisés :
  - `Organization` et `WebSite` sur l'accueil ;
  - `MobileApplication` sur `/application/` : nom, système, catégorie `LifestyleApplication`, `offers` seulement si le prix est réel ;
  - `Article` ou `NewsArticle` avec `headline`, `datePublished`, `dateModified`, `author`, `publisher`, `image`, `mainEntityOfPage` = canonique ;
  - `BreadcrumbList` ;
  - `FAQPage`, seulement si les questions sont **visibles** mot pour mot ;
  - `Recipe` pour les vraies fiches recettes ;
  - `CollectionPage` + `ItemList` pour les rubriques.
- **Interdits** : `Review` et `AggregateRating` sans avis réels (le contrôle les refuse), ainsi que les données qui ne sont pas dans la page.

## URL et migration

- **Ne jamais supprimer ni renommer une URL du sitemap** sans plan. GitHub Pages ne fait pas de 301. L'ancienne page reste en ligne, avec un lien visible vers la nouvelle et une canonique ajustée seulement si le contenu est équivalent.
- `/telecharger.html` est figée : elle est partagée sur WhatsApp.
- Les articles vivent sous `/magazine/<slug>/`, sans la rubrique dans l'URL. Le slug est en minuscules, sans accents, mots séparés par des tirets, 6 mots au maximum.
- Après tout ajout : `python3 scripts/build_sitemap.py`, puis `python3 scripts/check_site.py`. `lastmod` doit refléter une **modification réelle**, jamais la date du fichier.

## Maillage interne

- Chaque article est lié à sa rubrique, à 3 contenus associés et, si c'est pertinent, à un guide ou à un comparatif.
- Pas de page orpheline : chaque nouvelle URL a au moins 2 liens entrants (rubrique + accueil du magazine ou article voisin).
- Ancres descriptives (« organiser les repas d'une famille aux goûts différents »), jamais « cliquez ici ».

## GEO : être compris et cité par les assistants

Google indique que ses fonctions d'IA reposent sur les fondamentaux SEO ; aucun fichier « IA » spécial n'est requis. Pas de `llms.txt` présenté comme un levier garanti (voir `docs/seo-editorial.md`). Ce qui aide vraiment :
- **une réponse directe en tête** : le chapô et « L'essentiel » ;
- **des entités nommées sans ambiguïté** : noms d'études, revues, DOI, organismes, lieux, dates ;
- **des tableaux sémantiques** (`caption`, `th scope`) pour les chiffres ;
- **des sources primaires liées**, la date de mise à jour visible et l'auteur identifié ;
- des questions-réponses complètes et autonomes.

Ne jamais promettre une citation, un classement ou une indexation.

## Performance (signaux de page)

- LCP < 2,5 s sur mobile : image d'ouverture en `fetchpriority="high"`, police en `font-display: swap`, CSS unique et légère.
- CLS < 0,1 : `width`/`height` sur chaque image, dimensions réservées aux captures.
- INP : peu de JavaScript ; aucun script tiers.
- Mesurer avec `uv run scripts/qa/rendu.py` (LCP et CLS dans Chromium) ; ne pas inventer de score.
