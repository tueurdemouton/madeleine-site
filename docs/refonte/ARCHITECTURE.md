# Architecture du site — proposition

## Principes

1. **Aucune URL indexée ne disparaît.** Les 20 URL du sitemap restent valides, avec le même contenu ou un contenu équivalent.
   - GitHub Pages ne fait pas de redirection 301. Quand une page doit changer d'adresse, l'ancienne URL reste servie, avec une URL canonique vers la nouvelle et un lien visible.
   - On n'utilise pas de redirection `meta refresh` : la CSP interdit le script, et les moteurs la traitent mal.
2. **Les URL des contenus ne dépendent pas de leur rubrique.** Une rubrique peut être renommée sans casser les liens.
3. **Tout fonctionne sans JavaScript.** La recherche est la seule fonction qui en a besoin, et sans JavaScript elle renvoie vers les pages de rubrique.
4. **Rien de tiers.**
   - Ni connexion réseau, ni formulaire envoyé ailleurs : la CSP reste telle quelle.
   - La lettre d'information demande une décision (voir plus bas).

## Navigation (révisée le 29 novembre 2026, après les retours sur les trois directions)

**L'accueil présente l'application, et seulement elle.** Le magazine vit sur sa propre page, `/magazine/`, avec sa propre une, ses rubriques et sa lettre. Dans l'accueil, il n'apparaît que dans le menu et le pied de page.

Sur l'accueil et les pages de l'app :

```
Logo   Fonctionnalités   Comment ça marche   Questions  |  Le magazine   [Télécharger l'app]
```

Sur le magazine :

```
Logo | Le magazine        L'application   Le magazine   Recettes   À propos   [Télécharger l'app]
Science de l'assiette | Nutrition | Cuisine et techniques | Guides pratiques | Comparatifs | Rechercher
```

- **Sur mobile** :
  - le logo, le bouton « Télécharger l'app » et « Menu », un élément `<details>` qui fonctionne sans JavaScript ;
  - le bouton de l'app reste toujours visible, y compris dans le magazine.
- **Univers app** (accueil, fonctionnalités, téléchargement) :
  - le langage visuel de l'application ;
  - Nunito, la mascotte, les captures réelles et les boutons Android et iPhone.
- **Univers magazine** :
  - Fraunces, les filets et les figures légendées ;
  - la même palette et le même logo.

Maquettes : `docs/refonte/maquettes-v2/index.html` (l'accueil de l'app) et `magazine.html` (le magazine).

## Plan des URL

| Page | URL | Statut |
|---|---|---|
| Accueil = présentation complète de l'application | `/` | **existe**, refondue |
| L'application | `/` | l'accueil **est** la page de l'app ; pas de `/application/` séparée |
| Fonctionnalités | `/application/fonctionnalites/` | nouvelle, une section par fonction ; plus tard une page par fonction : `/application/liste-de-courses/`, `/application/demande-a-madeleine/`… |
| Télécharger | `/telecharger.html` | **existe, URL figée** (partagée sur WhatsApp) |
| Le magazine | `/magazine/` | nouvelle : à la une, dernières parutions, rubriques, lettre |
| Rubrique | `/magazine/<rubrique>/` | nouvelle, par exemple `/magazine/science-de-l-assiette/` |
| Article | `/magazine/<slug>/` | nouveau gabarit : URL **sans** la rubrique |
| Guides pratiques | `/guides/` et `/guides/<slug>/` | **existent, URL conservées** ; deviennent la rubrique « Guides pratiques » du magazine, au gabarit « guide » |
| Comparatifs | `/comparatifs/…` | **existent, URL conservées** ; rubrique du magazine, gabarit inchangé sur le fond |
| Méthode des comparatifs | `/comparatifs/methode/` | **existe** |
| Recettes | `/recettes/` et `/recettes/<slug>/` | nouvelles (gabarit recette, données `Recipe`) |
| Recherche | `/magazine/recherche/` | nouvelle (index statique, voir plus bas) |
| À propos | `/a-propos/` | nouvelle : mission, qui publie, comment |
| Méthode éditoriale | `/a-propos/methode-editoriale/` | nouvelle : sources, vérification, usage de l'IA, corrections |
| Mentions légales | `/mentions-legales/` | nouvelle, **obligatoire** (LCEN) ; informations à fournir par vous |
| Confidentialité | `/confidentialite.html` | **existe, URL conservée** |
| Flux | `/magazine/flux.xml` | nouveau (Atom), annoncé dans le `<head>` de chaque page |

### Rubriques du magazine (proposition)

| Rubrique | Couleur | Contenu |
|---|---|---|
| Science de l'assiette | pervenche | vulgarisation d'études récentes, issue de l'usine éditoriale |
| Nutrition | lilas | repères sourcés, sans régime ni promesse santé |
| Cuisine et techniques | beurre | gestes, conservation, batch cooking |
| Guides pratiques | caramel | les guides actuels (`/guides/`) : organisation, menus, budget |
| Comparatifs | blanc | les 13 comparatifs actuels |

Les couleurs ne servent que d'étiquettes et de fonds de rubrique, jamais de fond pour du texte courant en lavande (contraste insuffisant, voir DESIGN.md).

## Gabarits de contenu

Un seul gabarit HTML d'article, avec des blocs facultatifs ; le **type** choisit l'ouverture et les blocs attendus.

| Type | Ouverture | Blocs obligatoires | Données structurées |
|---|---|---|---|
| Actualité | titre, chapô, image | l'essentiel, sources | `NewsArticle` |
| Vulgarisation scientifique | titre, chapô, image, « Science de l'assiette » | l'essentiel, sommaire, encadré « c'est quoi ? », **ce que l'étude ne dit pas**, sources avec DOI | `Article` + `citation` |
| Dossier | grande ouverture, chapitres | sommaire, intertitres numérotés (vraie séquence), sources | `Article` |
| Guide pratique | titre, chapô, « ce que vous aurez à la fin » | étapes numérotées, exemple, document à télécharger | `Article` (+ `HowTo` non utilisé : Google ne l'affiche plus) |
| Recette | photo, titre, temps, portions | ingrédients, étapes, « dans l'app » | `Recipe` |
| Infographie | le graphique en ouverture | tableau de données accessible, source | `Article` + `Dataset` si les données sont publiées |

Les maquettes `docs/refonte/directions/*/article.html` montrent le gabarit « vulgarisation » avec un vrai contenu vérifié.

## Moteur éditorial (publication automatisée)

L'usine éditoriale produit déjà du contenu **structuré** (affirmations, extraits, sources). Le site doit en recevoir **des données, jamais du HTML** :

```
usine-editoriale  ──►  contenus/magazine/<slug>.json   (validé par un schéma)
                              │
scripts/build_magazine.py  ◄──┘   (Python, sans dépendance, comme build_comparisons.py)
   ├─ magazine/<slug>/index.html      (gabarit selon le type)
   ├─ magazine/<rubrique>/index.html  (listes)
   ├─ magazine/index.html, flux.xml, recherche-index.js
   ├─ JSON-LD + empreintes CSP
   └─ sitemap.xml (avec lastmod)
                              │
scripts/check_site.py + scripts/qa/rendu.py   (refus si un contrôle échoue)
```

- **Le schéma JSON refuse ce qui casserait la mise en page :**
  - titre trop long ;
  - chapô absent ;
  - image sans texte alternatif ni crédit ;
  - affirmation sans source ;
  - valeur d'infographie hors de 0 à 100.
- **Le générateur est la seule source de HTML** : un article ne peut contenir ni style ni classe inventée.
- **La CI régénère et compare**, comme pour les comparatifs aujourd'hui.

## Recherche

- La CSP interdit `connect-src`. L'index est donc un fichier JavaScript statique (`/magazine/recherche-index.js`), chargé comme un script local et généré par `build_magazine.py` : titres, chapôs, rubriques, URL.
- Recherche dans le navigateur, sans envoi ni journalisation.
- Sans JavaScript, la page affiche les rubriques et la liste complète des articles.

## Lettre d'information : décision nécessaire

La CSP actuelle interdit tout envoi (`form-action 'none'`, `connect-src 'none'`), et aucun service tiers n'est chargé.

| Option | Coût | Effet sur la sécurité |
|---|---|---|
| **A. Lien e-mail** « S'inscrire par e-mail » (`mailto:` avec objet prérempli) | gratuit | aucun ; inscription manuelle, ne passe pas à l'échelle |
| B. Formulaire vers un service d'envoi (Buttondown, Brevo… offres gratuites limitées) | gratuit au début, payant ensuite | ouvrir `form-action` à **un** domaine ; données personnelles chez un sous-traitant (politique de confidentialité à compléter) |
| C. Inscription dans l'app Madeleine | gratuit | aucune sur le site ; demande du développement côté app et serveur |

Les maquettes utilisent l'option A. **Aucun service ne sera ajouté sans votre accord.**

## Redirections et migration

| Ancien | Nouveau | Méthode |
|---|---|---|
| `/` (contenu app) | `/application/` pour le détail | l'accueil garde son URL et résume l'app ; liens internes |
| `/guides/` | reste ; présenté comme rubrique « Guides pratiques » | aucune |
| `/comparatifs/` | reste | aucune |
| — | `/magazine/…`, `/recettes/…`, `/a-propos/…` | créations ; ajout au sitemap |

Aucune page n'est supprimée. Le sitemap passe à `lastmod`, généré à partir de la date de modification réelle déclarée dans le contenu, jamais à partir de la date du fichier.
