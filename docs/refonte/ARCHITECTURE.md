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

## Navigation et ergonomie (révisée le 29 novembre 2026, troisième retour)

### La méthode

La navigation part de ce que viennent faire les visiteurs, pas de la liste des pages. Elle suit les conventions des sites web, pour que personne n'ait à apprendre le site (heuristiques de Nielsen, en particulier « cohérence et standards » et « reconnaître plutôt que se souvenir »).

**1. Les visiteurs et ce qu'ils cherchent**

| Visiteur | Arrive par | Veut | Page qui répond |
|---|---|---|---|
| Parent qui cherche une app de menus | recherche « appli menus semaine », WhatsApp | comprendre ce que fait l'app, puis l'installer | Accueil, L'application, Télécharger |
| Personne qui hésite avec un autre service | recherche « Jow ou… », « alternative HelloFresh », assistant IA | comparer honnêtement | **Comparatifs** |
| Personne qui cherche quoi cuisiner | recherche d'une recette | voir une recette complète | Recettes |
| Lecteur curieux de nutrition ou d'une étude | recherche d'actualité, réseau social | un article sourcé | Magazine |

Les comparatifs sont la page la plus proche de la décision d'installer, et celle que citent les moteurs de recherche et les assistants IA quand on leur demande « quelle application de menus choisir ». Ils ont donc leur place dans le menu principal, pas seulement dans le pied de page.

**2. Le menu reprend ce parcours, dans l'ordre**

```
Logo     L'application   Recettes   Comparatifs   Magazine     [Télécharger l'app]
```

**3. Les règles appliquées**

- **Mêmes en-tête et pied partout**, magazine compris : on ne doit jamais avoir l'impression de changer de site.
- **Tous les liens du menu ont le même style.** Le lien de la page en cours est souligné en lavande (`aria-current`).
- **Un seul bouton plein dans l'en-tête** : « Télécharger l'app », l'action principale du site.
- **Chaque lien du menu ouvre une vraie page**, jamais une ancre dans la page.
- **Pas de menu déroulant.** Les quatre liens restent visibles sur mobile, sur une ligne à partir de 360 px et sur deux lignes en dessous.
- **Le logo ramène à l'accueil**, et un fil d'Ariane (Accueil / Recettes, Accueil / Comparatifs) apparaît sur les pages de détail.
- **Le pied de page sert de plan du site** : l'application (fonctionnalités, recettes, comparatifs, questions, télécharger), le magazine, et Madeleine de Goût (à propos, mentions légales, confidentialité, contact).
- **Des liens d'un univers à l'autre** :
  - l'accueil mène aux recettes, aux comparatifs et au magazine ;
  - chaque fiche recette et chaque comparatif mène au téléchargement ;
  - les articles mènent à l'app par un encart discret.
- **Une seule place par type de contenu.** Les comparatifs ne sont plus une rubrique du magazine ; les guides pratiques en restent une.

Sources : `scripts/site/`. L'en-tête et le pied sont écrits dans chaque page par `construire.py`, puis `scripts/build_site.py` produit le site public.

## Plan des URL

| Page | URL | Statut |
|---|---|---|
| Accueil = présentation complète de l'application | `/` | **existe**, refondue |
| L'application | `/application/` | nouvelle : comment ça marche, les fonctions avec captures ; plus tard une page par fonction : `/application/liste-de-courses/`, `/application/demande-a-madeleine/`… |
| Questions | `/application/questions/` | nouvelle : la FAQ de l'app |
| Télécharger | `/telecharger.html` | **existe, URL figée** (partagée sur WhatsApp) |
| Le magazine | `/magazine/` | nouvelle : à la une, dernières parutions, rubriques, lettre |
| Rubrique | `/magazine/<rubrique>/` | nouvelle, par exemple `/magazine/science-de-l-assiette/` |
| Article | `/magazine/<slug>/` | nouveau gabarit : URL **sans** la rubrique |
| Guides pratiques | `/guides/` et `/guides/<slug>/` | **existent, URL conservées** ; deviennent la rubrique « Guides pratiques » du magazine, au gabarit « guide » |
| Comparatifs | `/comparatifs/…` | **existent, URL conservées** ; entrée du menu principal (plus une rubrique du magazine), même contenu, nouvel habillage |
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

Le gabarit « vulgarisation » est en ligne sur `/magazine/mycotoxines-produits-vegetaux/` avec un vrai contenu vérifié.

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
