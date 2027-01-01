# DESIGN.md — le système visuel de Madeleine de Goût

Ce fichier fait référence pour toute modification visuelle du site, à la main ou par le moteur éditorial automatisé. Les skills du projet (`.claude/skills/madeleine-*`) le résument et renvoient ici.

> **État au 29 novembre 2026 : la direction artistique n'est pas encore choisie.**
> - Le socle (§1 à §9) est commun aux trois propositions et ne changera pas.
> - Les valeurs propres à chaque direction sont au §10.
> - Une fois le choix fait, supprimer les deux autres variantes du §10 et mettre à jour cet encadré.

Les maquettes A, B et C ont été retirées après le choix (historique git) ; comparaison : `docs/refonte/DIRECTIONS.md`.

> **Décisions de l'utilisateur, 29 novembre 2026** (elles priment sur la suite du document) :
> - **Police : DM Serif Display** pour les titres, **DM Serif Text** pour la lecture des articles et **DM Sans** pour le texte et l'interface. Les mêmes pour l'app et le magazine ; Fraunces et Nunito ne sont plus utilisées sur le site. Les fichiers sont dans `docs/refonte/maquettes-v2/polices/` (OFL), et iront dans `fonts/` à la mise en production.
> - **L'accueil présente l'application**, avec des recettes réelles du catalogue cliquables (une fiche par recette). **Le magazine est une page à part** (`/magazine/`).
> - **Pas de menu déroulant** : les liens restent visibles. Ils ont tous le même style ; le seul bouton plein de l'en-tête est « Télécharger l'app ».
> - **Un seul habillage pour tout le site** : même en-tête, même pied de page, mêmes couleurs, cartes et polices pour l'app et le magazine. Le magazine se distingue par ses rubriques et sa typographie de lecture, pas par une autre mise en page.
> - **Chaque lien du menu ouvre une vraie page** : L'application, Recettes, Comparatifs, Magazine (Questions dans le pied de page), jamais une ancre dans l'accueil. Les règles et leur raison : `docs/refonte/ARCHITECTURE.md`, « Navigation et ergonomie ».
> - La confidentialité est une question de la FAQ, pas une section de l'accueil.
> - **Le site est généré** : sources dans `scripts/site/` (gabarits, CSS, données, `construire.py`), site public écrit par `scripts/build_site.py`. Ne jamais modifier une page publique à la main.

> **Refonte du 26 décembre 2026** (demandée par l'utilisateur ; elle prime sur la suite du document en cas d'écart) :
> - **La mascotte est la madeleine jaune de l'application**, animée. `mascotte.js` reprend son dessin et ses mouvements ; ses six états sont `happy`, `sad`, `thinking`, `cooking`, `celebrating` et `running`. Dans un gabarit : `<!-- mascotte:cooking #identifiant classe -->`. L'image fixe de `images/madeleine/` s'affiche sans JavaScript. L'ancien lapin n'est plus utilisé.
> - **Le mouvement a un rôle** : les assiettes se posent autour de Madeleine à l'arrivée sur l'accueil, les contenus montent au défilement, Madeleine réagit quand on la touche et suit les étapes du générateur. Tout s'arrête avec `prefers-reduced-motion`, et le lien « Figer la mascotte » du pied de page l'arrête pour tout le site (WCAG 2.2.2).
> - **La scène lavande** (`--scene`, `#D9CCF7`), avec son bord festonné comme un moule à madeleines, ouvre l'accueil, le générateur, les comparatifs et les recettes. C'est le signe distinctif du site ; une seule par page.
> - **Le bouton principal est chocolat**, le lien violet encre.
> - **Six liens dans le menu** : L'application, Menus, Recettes, Comparatifs, Magazine, Mon espace. Toujours visibles, toujours sans menu déroulant.
> - **Le tian de l’accueil** (1er janvier 2027, demandé par l’utilisateur ; `.tian`, `tian.js`, `tian.css`) : la page défile pour de vrai, six blocs de couleur de la charte (lavande, beurre, caramel, chocolat, pervenche, beurre voilé) passent derrière un plat en 3D qui reste en place et se remplit, un geste de recette par bloc. 240 images AVIF à fond transparent (`images/tian/`). La molette choisit le bloc et fait avancer les images calmes de son `data-image` (« 127 144 ») ; entre deux blocs, la chute et le rangement se jouent d’eux-mêmes, à pleine cadence. Avancées une à une par le défilement, les images ne changeaient que 13 fois par seconde et donnaient une impression de lag : ne pas y revenir. Décor : un grand mot ton sur ton qui glisse derrière le plat, un rai de soleil et de gros légumes coupés par le bord, avec une ombre nette (`images/tian/decor/`). C’est la seule séquence de ce type sur le site. Chaque bloc porte le bord en coquille. L’animation ne se charge qu’au premier défilement, sauf sa première image. Sur téléphone, un texte ne se montre qu’une fois passé au-dessus du plat. Sans JavaScript, sans AVIF, avec `prefers-reduced-motion`, en économie de données ou mascotte figée : le plat fini et les six blocs en texte. Le lien « Passer l’animation » reste visible. Pas de mention « textures générées par IA » : choix de l’utilisateur, le 1er janvier 2027 (exception à la règle des images générées, pour cette animation seulement).
> - **Une entrée animée ne déplace que par `translate`, `scale` ou `transform`**, jamais par `left`, `top`, `width` ou `margin` : sinon la page compte comme instable (CLS). C’était le cas des assiettes de l’accueil jusqu’au 1er janvier 2027.
> - **Un comparatif se lit dans cet ordre** : la réponse, « choisissez Madeleine si » et « choisissez l'autre si », le tableau des sept mêmes questions, les étapes, les questions, les sources. Un statut est toujours écrit en toutes lettres (oui, en partie, non, pas besoin, non précisé), jamais par la seule couleur.

## 0. Ce que le site doit faire ressentir

Une **marque**, deux **univers** :

| | Univers application | Univers éditorial |
|---|---|---|
| Rôle | donner envie d'essayer l'app, montrer ce qu'elle fait | informer avec rigueur, donner confiance |
| Ton | chaleureux, concret, ludique sans être enfantin | élégant, précis, sourcé |
| Typographie dominante | Nunito (celle de l'app) | Fraunces |
| Images | captures **réelles** de l'app, mascotte | photographies, infographies |
| Pages | accueil (encart), `/application/`, `/telecharger.html` | `/magazine/`, articles, `/guides/`, `/comparatifs/`, `/recettes/` |

Ce qui les relie partout :
- la palette de la charte ;
- le logo manuscrit ;
- l'encre chocolat ;
- le signe distinctif de la direction retenue.

## 1. Couleurs

Source : `Palettes.charte` dans l'app (`sharedUI/.../theme/Palette.kt`). **Aucune couleur hors de cette liste**, sauf les teintes dérivées ci-dessous, calculées pour le contraste.

| Jeton | Valeur | Rôle |
|---|---|---|
| `--creme` | `#FFF8E9` | fond de page |
| `--chocolat` | `#3E2A1B` | texte, titres, filets ; fond sombre (direction B) |
| `--lavande` | `#8B7CC7` | couleur de marque : formes, barres de graphique, grands titres seulement |
| `--lilas` | `#CD8DF8` | rubrique Nutrition, fonds d'accent |
| `--pervenche` | `#A7B7E8` | rubrique Science de l'assiette |
| `--caramel` | `#E6B668` | étiquettes, rubrique Guides pratiques |
| `--beurre` | `#FCD88B` | encarts, lettre d'information, accent sur fond sombre |
| `--blanc` | `#FFFFFF` | figures, tableaux (hors charte, comme dans l'app) |

Teintes dérivées (même teinte, luminosité réduite) :

| Jeton | Valeur | Contraste sur crème | Usage |
|---|---|---|---|
| `--lavande-encre` | `#5845A2` | 7,1:1 | liens, bouton principal (texte blanc : 7,6:1) |
| `--caramel-encre` | `#724E13` | 7,0:1 | petits libellés de rubrique |
| `--brun-texte` | `#5F5247` | 7,1:1 | texte secondaire, légendes |
| `--sable` | `#F1E3C9` | — | filets clairs, fond des barres (bordure de l'app) |
| `--lavande-voile` | `#ECE7F7` | — | fond d'encadré |
| `--beurre-voile` | `#FDEBC4` | — | fond d'encadré (= `accentSoft` de l'app) |

### Règles de contraste (mesurées, WCAG 2.2)

- Le texte chocolat passe sur :
  - crème (12,8) ;
  - blanc (13,5) ;
  - beurre (9,9) ;
  - caramel (7,3) ;
  - pervenche (6,8) ;
  - lilas (5,6).
- **La lavande `#8B7CC7` ne porte jamais de texte courant.**
  - Blanc sur lavande : 3,6:1. Chocolat sur lavande : 3,7:1.
  - Admis seulement pour un titre de 24 px et plus.
- **Le texte lavande sur crème fait 3,4:1** : interdit sous 24 px. Utiliser `--lavande-encre`.
- Le texte secondaire de l'app (`#786859`, 5,1:1) est admis, mais `--brun-texte` est préféré.
- Le gris discret de l'app (`#A89B8C`, 2,6:1) est **interdit pour du texte** sur le site.
- Le focus visible fait 3 px, en `--lavande-encre` sur fond clair et en `--beurre` sur fond chocolat.

## 2. Typographie

Deux familles, hébergées localement (`/fonts/`, licence OFL).

| Famille | Fichier | Rôle |
|---|---|---|
| **Fraunces** (variable : `opsz` 9–144, `wght` 100–900, `SOFT` 0–100, `WONK` 0–1) | `fraunces-latin.woff2`, `fraunces-italique-latin.woff2` | titres, chapôs, texte d'article (directions A et B) |
| **Nunito** (variable : `wght` 200–1000) | `nunito-latin.woff2`, `nunito-italique-latin.woff2` | interface, boutons, métadonnées, univers app, texte d'article (direction C) |

- On n'ajoute **pas de troisième famille**.
- Pas de Georgia ni de police système en titre : le rendu changerait selon le téléphone.
- Les fichiers Fraunces actuels gardent tous les axes (127 et 156 Ko). Après le choix, les réduire aux axes utilisés avec `fontTools.varLib.instancer` : objectif sous 60 Ko chacun.

### Échelle

| Jeton | Taille | Usage |
|---|---|---|
| `--t-une` | `clamp(2.25rem, 5.2vw, 4.1rem)` | titre de une, titre d'article (h1) |
| `--t-section` | `1.75rem` | titre de section (h2) |
| `--t-chapo` | `clamp(1.15rem, 1.9vw, 1.4rem)` | chapô (Fraunces italique en A et B) |
| `--t-lecture` | `1.1875rem` (19 px), interligne 1,62 | texte d'article en Fraunces (`opsz` 14) |
| `--t-lecture-sans` | `1.125rem` (18 px), interligne 1,7 | texte d'article en Nunito (direction C) |
| `--t-courant` | `1.0625rem` (17 px), interligne 1,6 | texte d'interface |
| `--t-meta` | `0.875rem` (14 px) | métadonnées, fil d'Ariane |
| `--t-mini` | `0.8125rem` (13 px) | légendes, crédits ; **minimum absolu** |

Règles :
- **Longueur de ligne** : `--mesure: 38rem`, soit environ 68 caractères. Jamais plus de 80.
- **Titres** :
  - `text-wrap: balance` ;
  - interlettrage légèrement négatif (de −0,02 à −0,03 em) au-dessus de 40 px seulement ;
  - jamais de capitales.
- **Pas de mot isolé coloré ou en italique dans un titre.** Si un titre a besoin d'emphase, c'est le chapô qui la porte.
- **Pas de surtitre décoratif** au-dessus de chaque titre. Un libellé au-dessus d'un titre doit dire quelque chose : la rubrique, ou « Nouvelle étude ».
- **Chiffres** : `font-variant-numeric: tabular-nums` dans les tableaux et infographies.
- **Typographie française** :
  - espace insécable avant `: ; ! ?` et dans « » ;
  - apostrophe typographique ’ ;
  - pourcentages « 98,9 % » ;
  - dates « 29 novembre 2026 ».

## 3. Espacements, grille, points de rupture

- **Espacements** (multiples de 4 px) : `0.25 · 0.5 · 0.75 · 1 · 1.5 · 2 · 2.5 · 3 · 4 · 6 rem`. Aucune autre valeur.
- **Page** : largeur maximale `--page: 78rem` ; gouttière `--goutiere: clamp(1rem, 4vw, 2.5rem)`.
- **Grille** :
  - 12 colonnes sur ordinateur ;
  - l'article fait `14–15rem` de marge (sommaire) plus `--mesure` ;
  - la une fait 2/3 pour l'article et 1/3 pour l'application.
- **Points de rupture** : `48rem` (tablette) et `64rem` (ordinateur), en `min-width`, mobile d'abord. Pas d'autre point de rupture sans raison écrite.
- **Formats vérifiés à chaque modification** : 320, 390, 820 et 1440 px.

## 4. Composants

Chaque composant a une seule définition CSS. Le moteur éditorial n'utilise que ces classes.

| Composant | Classe | Règle |
|---|---|---|
| En-tête | `.tete` | logo, navigation, bouton « Télécharger l'app » toujours visible, y compris sur mobile |
| Menu mobile | `.menu-mobile` (`<details>`) | fonctionne sans JavaScript ; cible de 44 px |
| Bouton principal | `.bouton` | **une seule** action principale par écran ; libellé verbe + objet (« Essayer gratuitement », « S'inscrire par e-mail ») |
| Petit bouton | `.bouton-petit` | en-tête uniquement |
| Lien d'action | `.lien` | Nunito 800, `--lavande-encre`, souligné |
| Étiquette | `.etiquette`, `.article-rubrique` | une par contenu, au plus ; pas de pastilles multiples |
| Une | `.une` | un article et l'encart de l'application |
| Encart application | `.encart-app` | capture réelle, une phrase, un bouton, la mention des plateformes |
| Capture de l'app | `figure` + `figcaption` | **toujours une capture réelle**, légendée « capture de la bêta » ; jamais de maquette présentée comme le produit |
| Figure | `figure` > `img` + `figcaption` (+ `.credit`) | légende utile + crédit ; « Illustration générée par IA » quand c'est le cas |
| L'essentiel | `.en-bref` | 3 points au maximum, en tête d'article |
| Sommaire | `.sommaire` | à partir de 3 sections ; fixe en marge sur ordinateur |
| Appel de note | `.appel` | chiffre en exposant, lien vers `#source-n` ; **une affirmation factuelle = au moins un appel** |
| Encadré | `.encadre` | une notion expliquée, 60 mots au maximum |
| Citation | `.citation` | traduction fidèle + texte original + source |
| Infographie | `.infographie` | **un vrai `<table>`** (légende, en-têtes `scope`), barres en CSS ; valeur par `data-valeur` (0–100), pas de style en ligne |
| Questions | `.questions details` | réponses sourcées ; reprises en `FAQPage` si elles sont visibles |
| Sources | `.sources ol` | auteurs, titre, revue, année, DOI ou URL, date de consultation |
| Partage | `.partage` | liens simples (e-mail, WhatsApp, copier) ; aucun script tiers |
| Promotion contextuelle | `.promo` | **une** par article, après le corps du texte, liée au sujet |
| À lire aussi | `.associes` | 3 contenus, même rubrique ou sujet voisin |
| Lettre | `.lettre` | voir ARCHITECTURE.md (lien e-mail tant que rien d'autre n'est décidé) |

## 5. Images

**Politique**
1. **Captures de l'app** : réelles, en français, datées ; provenance dans `images/application/README.md`.
2. **Photographies réelles** : préférées pour le magazine. Pas de banque d'images payante sans accord.
3. **Images générées par IA** (usine éditoriale, Ming-Image) : admises comme illustrations, **toujours signalées** dans la légende. Elles sont interdites :
   - comme preuve d'un résultat ;
   - pour représenter une personne réelle, une marque ou un produit identifiable ;
   - avec du texte ou un faux logo dans l'image. Vérifier chaque image : un faux emballage « BETIOR OMAT PILK » a déjà été généré.
4. Aucune image ne porte de texte : le texte est en HTML.

**Style photographique**
- Lumière naturelle latérale ; matières mates : lin crème (directions A et C) ou ardoise sombre (direction B).
- Palette caramel, chocolat et crème. Pas de saturation forcée, pas de vapeur ajoutée.
- Cadrages : plongée aux trois quarts pour les plats, vue zénithale pour les ingrédients.

**Formats**

| Usage | Proportions | Largeurs |
|---|---|---|
| Ouverture d'article | 5:3 | 1000, 1088 et 1600 si la source le permet ; **jamais agrandie** |
| Vignette | 4:3 | 320, 640 |
| Recette | 4:5 | |
| Fenêtre madeleine | 5:6 | |

- Format WebP, qualité 75–80. Toujours `width`/`height`, `srcset`/`sizes`, `loading="lazy"` hors du premier écran et `fetchpriority="high"` sur l'image d'ouverture.
- **Texte alternatif** : décrit ce que l'image apporte ; vide (`alt=""`) si elle est purement décorative ou redondante avec le titre lié.

## 6. Icônes

Le moins possible : un libellé vaut mieux qu'une icône.
- Les icônes existantes sont les logos Android et Apple : Font Awesome Free, licence CC BY 4.0 (`images/PLATFORM-ICONS-LICENSE.txt`).
- Une nouvelle icône : trait de 1,75 px, chocolat, grille de 24 px, fichier SVG local, accompagnée d'un texte.

## 7. Mouvement

- **Aucune animation au chargement ni à l'apparition au défilement.** L'actuel `effects.js` sera retiré à la refonte.
- Seulement des réponses à une action (ouvrir un `<details>`, survol), de 200 ms au plus.
- `prefers-reduced-motion` coupe tout.

## 8. Accessibilité et qualité minimale

- WCAG 2.2 AA :
  - axe-core sans violation ;
  - un seul `h1`, sans saut de niveau ;
  - lien d'évitement ;
  - langue `fr`.
- Cibles tactiles : 44 × 44 px pour la navigation et les boutons ; 24 px au minimum ailleurs.
- Aucune information portée par la couleur seule : la rubrique est aussi écrite en toutes lettres.
- Le site fonctionne sans JavaScript.
- CSP inchangée :
  - pas de style ni de script en ligne ;
  - pas d'attribut `style` ;
  - aucune ressource externe.

## 9. À ne jamais faire

Les marques d'un site « généré » relevées à l'audit, et les défauts types :
- un surtitre en capitales espacées au-dessus de chaque section ;
- un mot coloré ou en italique dans un titre ;
- des métadonnées liées par des points médians (« A · B · C ») ;
- la flèche « → » ajoutée aux liens ;
- les mêmes cartes arrondies avec la même ombre partout ;
- les dégradés décoratifs ;
- des numéros 01 / 02 / 03 pour un contenu qui n'est pas une séquence ;
- des apparitions en fondu à chaque section ;
- des étoiles ou une note sans avis vérifiés ;
- des chiffres, des témoignages ou des auteurs inventés ;
- une maquette présentée comme une capture ;
- « testé » sans test réel.

## 10. Valeurs propres à chaque direction *(une seule restera)*

### A — Le Cahier

- **Fond** : crème. Un cadre de 1 px chocolat autour de la page (à partir de 64rem) ; filets de 1 px chocolat (`--filet`) et à 22 % (`--filet-fin`).
- **Titres** : Fraunces 380, `opsz` 110–120, `SOFT` 0. Chapô en Fraunces italique.
- **Texte d'article** : Fraunces 380, `opsz` 14, 19 px.
- **Boutons** : rectangulaires (rayon 4 px), en `--lavande-encre` ; bouton secondaire chocolat.
- **Étiquettes** : aplat caramel, texte chocolat.
- **Signature** : la figure numérotée (« Fig. 1 ») avec légende en italique et filet de rappel. Les captures de l'app sont traitées comme des planches annotées.
- **Cartes** : aucune. Les contenus sont séparés par des filets verticaux et horizontaux.

### B — Grand Format

- **Fond** : chocolat ; le crème est réservé à la lecture et à l'encart de l'app. Un filet beurre de 2 px ouvre chaque section.
- **Titres** : Fraunces 220–300, `opsz` 144. Chapô en Fraunces italique beurre sur fond sombre.
- **Texte d'article** : Fraunces 360, sur crème.
- **Boutons** : pilules (999 px), beurre sur fond sombre, chocolat sur fond clair.
- **Signature** : l'ouverture photo plein cadre et le filet beurre.
- **Prérequis** : des photographies de très grande qualité à chaque article.

### C — Gourmand

- **Fond** : crème, avec des aplats de la charte, un par rubrique ou par bloc (beurre, pervenche, lilas, caramel). Rayon de 2rem pour les champs, 999 px pour les boutons.
- **Titres** : Fraunces 700–800, `opsz` 144, `SOFT` 100, `WONK` 1.
- **Texte d'article** : Nunito 450, 18 px.
- **Signature** :
  - la **fenêtre madeleine**, une arche festonnée (maquette retirée, voir l'historique git) ;
  - le **fil pointillé** chocolat entre les sections ;
  - la pastille inclinée.
- **Risque** : l'aspect « carte arrondie » si les champs se multiplient. Trois champs colorés au plus par écran.
