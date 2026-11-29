# Trois directions artistiques — à choisir avant la refonte

Les trois directions prolongent sur le web les trois propositions des carrousels Instagram (`usine-editoriale/direction-artistique/`). **Un seul choix vaut pour le site et pour les carrousels.**

Elles partagent le même socle (`DESIGN.md` §1 à §9) :
- la palette de l'app ;
- Fraunces et Nunito ;
- le logo et la mascotte ;
- la même structure de page et le même contenu réel.

Ce qui change, c'est la composition, le traitement typographique et le signe distinctif.

**Maquettes navigables** : ouvrir `docs/refonte/directions/<direction>/index.html` et `article.html` avec `scripts/qa/rendu.py`, ou dans un navigateur depuis la racine du dépôt.
- L'article est réel : l'étude Food Control 2026 sur les mycotoxines, et chaque phrase renvoie à un extrait de source.
- Les autres titres d'articles sont des exemples du calendrier éditorial.
- Les images d'ouverture sont générées par IA et signalées comme telles.

**Contrôles passés par les 6 pages** (Chromium et WebKit, 390, 820 et 1440 px) :
- axe-core WCAG 2.2 AA sans violation ;
- aucun débordement ;
- un seul `h1` ;
- contrastes calculés.

Premiers écrans sur ordinateur, dans l'ordre A, B, C :

![Premiers écrans](captures/directions/premiers-ecrans-ordi.webp)

## A — « Le Cahier »

*Un carnet de laboratoire culinaire. Papier crème, encre chocolat, filets fins, figures numérotées.*

![A, accueil](captures/directions/a-cahier-accueil.webp)
![A, article](captures/directions/a-cahier-article.webp)

**Accueil :**
- une page encadrée d'un filet chocolat ;
- en tête, une ligne de date (« Samedi 29 novembre 2026 ») et une devise (« Science, cuisine et nutrition, vérifiées ») ;
- la une sur deux tiers, **l'encart de l'application sur le dernier tiers, séparé par un filet vertical**, comme l'encart d'un journal ;
- les rubriques présentées comme une table des matières ;
- les captures de l'app traitées en « planches » légendées (« Fig. 2 »).

**Article :**
- texte en Fraunces (on lit un livre) ;
- notes numérotées ;
- sommaire en marge ;
- infographie en barres lavande dans un cadre blanc ;
- encadré beurre ;
- citation entre deux filets.

| Points forts | Limites |
|---|---|
| La plus **crédible** pour un média scientifique ; ressemble à NYT Cooking ou Cook's Illustrated sans les copier | La plus sobre : l'univers app y est moins « fun » |
| L'app et le magazine sont visibles **dans le même premier écran**, sur ordinateur | Les filets et cadres doivent rester parfaitement alignés : exigeante en finition |
| Fonctionne avec des images moyennes : le cadre et la légende les valorisent | Proche de l'esthétique « broadsheet » souvent associée aux pages générées. La différence tient aux couleurs de la charte, aux figures numérotées et au logo manuscrit |
| Très facile à produire automatiquement : peu de variantes | |

## B — « Grand Format »

*Le reportage. Aplats chocolat, photos plein cadre, Fraunces très fin en grand corps, filet beurre.*

![B, accueil](captures/directions/b-grand-format-accueil.webp)
![B, article](captures/directions/b-grand-format-article.webp)

**Accueil :**
- l'ouverture photo occupe tout l'écran, avec le titre posé dessus ;
- puis l'application sur fond crème, avec un très grand téléphone qui déborde dans la section suivante ;
- le magazine en grande image avec une liste de titres ;
- les fonctions sur fond nuit.

**Article :**
- ouverture sombre centrée, avec un chapô en italique beurre ;
- photo pleine largeur ;
- lecture sur crème avec une lettrine ;
- infographie sur fond chocolat qui sort de la colonne ;
- citation en très grand.

| Points forts | Limites |
|---|---|
| La plus **spectaculaire** et la plus « magazine haut de gamme » | **Exige une photo excellente pour chaque article.** Aujourd'hui, seules des images générées sont disponibles |
| Les titres fins en grand corps sont très élégants | Sur ordinateur, **l'app n'apparaît pas dans le premier écran** (seulement le bouton de l'en-tête) |
| | Le fond chocolat rend le site plus lourd à lire longtemps ; les pages de lecture doivent revenir au crème |
| | Le logo doit exister en version crème. La version actuelle est une recoloration provisoire |

## C — « Gourmand »

*Les aplats de la charte, la fenêtre madeleine, le fil pointillé.*

![C, accueil](captures/directions/c-gourmand-accueil.webp)
![C, article](captures/directions/c-gourmand-article.webp)

**Accueil :**
- deux champs côte à côte : **l'application** (beurre, avec la mascotte et la capture dans une fenêtre madeleine) et **la une du magazine** (pervenche) ;
- les rubriques en pastilles de couleur ;
- des cartes de rubrique colorées ;
- un fil pointillé entre les sections.

**Article :**
- en-tête dans la couleur de la rubrique ;
- image dans la fenêtre madeleine ;
- texte en Nunito, comme dans l'app ;
- encadrés en aplats.

| Points forts | Limites |
|---|---|
| La plus **proche de l'app** et la plus chaleureuse ; la mascotte y est chez elle | Le risque d'un site « ludique » qui affaiblit la crédibilité scientifique |
| **App et magazine visibles et égaux dans le premier écran**, sur tous les formats | Les cartes colorées arrondies frôlent le défaut « cartes partout ». Règle : 3 champs colorés au plus par écran |
| La fenêtre madeleine est un signe **propre à la marque** | La forme festonnée, dessinée ici par programme, devra être redessinée par un illustrateur pour être vraiment belle |
| Bien adaptée à Instagram | |

## Recommandation

**A — Le Cahier**, en lui empruntant **la fenêtre madeleine de C pour l'univers application seulement** : page `/application/`, encart de l'accueil, page de téléchargement.

- Votre objectif premier est la crédibilité d'un média professionnel sur l'alimentation et la science. A est la direction qui la sert le mieux, avec les images dont vous disposez aujourd'hui.
- A est la seule à montrer l'app et le magazine **dans le même premier écran sur ordinateur, sans hiérarchie confuse** : la une domine, l'app est l'encart. Sur mobile, le bouton « Télécharger l'app » reste dans l'en-tête.
- La fenêtre madeleine donne à l'univers app la chaleur qui manque à A, sans entrer dans les articles.
- B est à garder en réserve pour des **dossiers exceptionnels** (un gabarit « grand format » occasionnel), le jour où il y aura de vraies photographies.

## Ce que je ferai après votre choix

1. Mettre à jour `DESIGN.md` §10 et réduire Fraunces aux axes utiles (moins de 60 Ko par fichier).
2. Écrire une feuille de style unique qui remplace `style.css` et `design.css`, sans changer aucune URL.
3. Construire `scripts/build_magazine.py`, le schéma de contenu, `/magazine/`, les rubriques, la recherche statique et le flux Atom.
4. Refaire, une par une, l'accueil, `/application/`, les guides et les comparatifs (le générateur), puis `/telecharger.html`, en gardant ses deux parcours. Chaque page passe par le skill `madeleine-visual-quality-assurance` avant de passer à la suivante.
5. Ajouter `/a-propos/`, la méthode éditoriale et `/mentions-legales/`. Pour les mentions légales, j'aurai besoin de l'éditeur, de l'adresse et du directeur de la publication.

## Décisions qui vous reviennent

- **La direction** (A, B ou C, ou A avec la fenêtre de C).
- **La lettre d'information** : lien e-mail, service d'envoi (gratuit au début, données chez un sous-traitant) ou inscription dans l'app.
- **La signature des articles** : votre nom, ou « la rédaction de Madeleine de Goût » avec la méthode publiée.
- **Les informations des mentions légales.**

## Retour du 29 novembre 2026 et maquette v2

Aucune des trois directions n'a convenu : **on ne comprenait pas assez que Madeleine de Goût est d'abord une application de cuisine.**

La maquette v2 (`docs/refonte/maquettes-v2/`) en tire les conséquences :
- **L'accueil présente uniquement l'application**, dans le langage visuel de l'app :
  - premier écran : « Les dîners de la semaine, prêts pour toute la famille », les boutons Android et iPhone, la capture « Ma semaine » et la mascotte (détourée) ;
  - puis les trois promesses, « Comment ça marche » en trois étapes, les fonctions avec leurs captures réelles, « Et aussi » (les autres fonctions), la confidentialité, les questions et l'appel final.
- **Le magazine a sa propre page** (`magazine.html`), en style éditorial. L'accueil ne le mentionne que dans le menu et le pied de page.
- Il manque des **captures réelles en français** de plusieurs écrans : le frigo en photo, Demande à Madeleine, la fiche recette, le profil du foyer, le mode magasin et l'itinéraire. Leur emplacement est marqué dans la maquette.

### Deuxième retour, 29 novembre 2026

- **Police retenue : DM Serif Display et DM Sans** (avec DM Serif Text pour la lecture), la même pour l'app et le magazine.
- **Les recettes sont sur l'accueil** (« Ce soir, on mange quoi ? ») : 6 recettes réelles du catalogue, chacune avec sa fiche complète (`maquettes-v2/recettes/<recette>.html`, générée par `construire.py`, anciennement `generer_recettes.py` à partir de `recettes-catalogue.json`). Une fiche comprend les temps, les portions, le niveau, les ingrédients avec leurs quantités, les étapes, la conservation et l'encart « Dans l'application ».
- **Plus de menu déroulant** : les liens sont toujours visibles, sur deux lignes sur mobile ; « Le magazine » est un bouton chocolat bien distinct.

### Troisième retour, 29 novembre 2026

- **Le magazine doit appartenir au même site.** L'ancienne page reprenait la direction A : cadre, filets, autre en-tête. Désormais le magazine et ses articles ont le même en-tête, le même pied de page, les mêmes cartes arrondies et le même fond crème que l'accueil. Le magazine se reconnaît à ses rubriques, à sa une et au DM Serif Text des articles.
- **Plus d'ancres dans le menu.** « Recettes », « Fonctionnalités » et « Questions » faisaient défiler l'accueil ; ce sont maintenant des pages : `recettes.html` (tout le catalogue de la maquette), `fonctionnalites.html` (comment ça marche, captures, « Et aussi »), `questions.html`. L'en-tête garde trois liens, Recettes, Fonctionnalités et Magazine ; Questions est dans le pied de page et au bas des pages de l'app.
- L'accueil garde l'essentiel (premier écran, recettes, comment ça marche) et ajoute une vitrine de trois articles du magazine pour passer d'un univers à l'autre.
- En-tête et pied sont écrits par `maquettes-v2/construire.py` dans toutes les pages, pour qu'ils restent identiques.

### Quatrième retour, 29 novembre 2026 : le magazine doit faire professionnel

- Les rubriques en pastilles arrondies (« À la une », « Science de l'assiette »…) ressemblaient à des filtres d'application et menaient à des liens vides.
- Nouvelle page sur le modèle de NYT Cooking et Serious Eats :
  - une manchette (« Le magazine », devise, date) sur un filet ;
  - les rubriques en petites capitales sur un filet, chacune vers sa vraie page ;
  - l'article à la une à côté de la colonne « Dernières parutions » ;
  - un index des rubriques, une sélection de recettes, « Notre méthode » et la lettre, sur filets.
- La rubrique est la seule couleur forte : étiquette caramel en petites capitales, plus de pastille.
- Rubriques tirées de la ligne éditoriale : Science de l'assiette, Nutrition, De saison, Organisation et budget, Guides pratiques. Chacune a sa page (`maquettes-v2/magazine/*.html`, et `guides.html`).
- Contenus réels : l'étude et le guide. Les autres titres sont des exemples du calendrier éditorial, marqués « Titre d'exemple » et sans lien.
- Tout est généré par `construire.py` (liste `ARTICLES`), comme le moteur éditorial le fera.

### Cinquième retour, 29 novembre 2026 : les articles et l'accueil

- **Un article par rubrique vide**, rédigé à partir de sources officielles lues le jour même (Santé.fr pour l'Anses et Santé publique France, l'outil Impact CO2 de l'ADEME, les fiches du catalogue de l'app) :
  - Nutrition : « Les protéines du dîner » ;
  - De saison : « Les légumes de décembre » ;
  - Organisation et budget : « Batch cooking d'hiver ».

  Les images ont été générées par ChatGPT (outil image_gen) et sont signalées comme telles. ChatGPT a relu les faits à partir des extraits de sources ; ses 21 remarques ont été appliquées, sauf trois qui portaient sur des fonctions de l'app visibles dans les captures. Les titres d'exemple ont disparu du magazine.
- **Accueil refait avec des captures iPhone**, prises sur un simulateur dédié avec le foyer de démonstration du serveur local :
  - le premier écran dit tout de suite ce que fait l'app (trois atouts) et montre trois iPhone : la semaine, la liste de courses et une fiche recette ;
  - « Comment ça marche » s'appuie sur trois captures (quels repas, menus prêts, courses) ;
  - une section « Et pour tous les soirs » présente Demande à Madeleine, les recettes avec ce qu'on a et la fiche chiffrée.

  Les captures sont dans `maquettes-v2/img/iphone/`. La page L'application les utilise aussi.
