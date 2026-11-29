# Benchmark — huit références, ce qu'on en retient

Les captures ont été prises le 29 novembre 2026 avec Playwright, sur ordinateur (1440 px) et mobile (390 px). Pour chaque site : la page d'accueil, une page article ou recette, et la page de l'app quand elle existe.

Ces captures restent en local (`preview/benchmark/`, non versionné) : ce sont des pages d'autres éditeurs, on ne les republie pas.

- **BBC Good Food n'a pas pu être capturé.** Un mur de consentement (contentpass) redirige vers une offre d'abonnement sans publicité. Ce qui suit pour ce site vient de sa structure connue, et je l'indique comme tel.
- **National Geographic et Bon Appétit** affichent une fenêtre de consentement qui masque en partie la page. National Geographic annonce « 1 039 partenaires », Bon Appétit 226. Le contraste avec un site sans aucun traceur est en soi un argument pour Madeleine.

On ne copie rien : on garde les principes, puis on cherche ce qui appartient à Madeleine. Le magazine s'inspire aussi des références déjà étudiées pour les carrousels (`usine-editoriale/direction-artistique/LISEZMOI.md`) :
- Cook's Illustrated ;
- le numéro « Food » du New Yorker ;
- Move for Hunger ;
- Mochi 101 ;
- Pizza All Day.

## Côté application

### Yuka
- **Composition :** un premier écran blanc, le titre « Faites les bons choix pour votre santé », les badges App Store et Google Play, puis un téléphone avec la mascotte carotte qui en sort.
- **Après le premier écran :** trois arguments d'indépendance illustrés (« Aucune influence des marques », « Pas de publicité »), puis une section par fonction, chacune avec une capture.
- **Blog :**
  - des rubriques en onglets (« Tous », « Fondamentaux », « Décryptage ») et une loupe ;
  - des cartes avec date et durée (« 02 novembre 2026 — 14 minutes ») ;
  - des illustrations peintes maison pour les saisons.
- **Typographie :** une sans-serif ronde, plus des titres manuscrits pour le côté chaleureux.
- **Conversion :**
  - les badges des stores dès le premier écran ;
  - l'indépendance mise en avant comme preuve.

**À retenir :**
- La mascotte *sort* de l'écran du téléphone : elle agit, elle ne décore pas.
- L'indépendance (« aucune influence des marques ») est un argument de confiance en soi. Madeleine a l'équivalent : aucun traceur, aucune publicité, des sources citées.
- Le blog est un vrai rayon du site, avec rubriques et recherche.

### Headspace
- **Composition :** grands aplats de couleur vive (jaune, orange, bleu) et personnages ronds illustrés. Une barre promotionnelle en haut, une offre en tête (« 50 % de réduction »).
- **Choisir par besoin :** « What kind of Headspace are you looking for? », avec une liste d'intentions (« Stress less », « Sleep soundly »), chacune avec une petite icône.
- **Articles :** un sommaire « In this article » en tête et des boutons de partage.
- **Conversion :**
  - la même action répétée partout (« Get 50 % off ») ;
  - des preuves chiffrées (« 10 days… 14 % decrease in stress ») avec leur source.

**À retenir :**
- Entrer par l'intention du visiteur, pas par la fonction : « Je manque de temps le soir », « Mes enfants n'aiment rien ».
- Un sommaire en tête d'article.
- Une seule action, répétée.
- À éviter : la pression de l'offre limitée et la bannière de cookies plein écran.

### ZOE
- **Composition :** bleu nuit et jaune vif. Logo en serif cursive, titres en sans-serif grasse très serrée. Les deux mondes sont visibles dès le menu : « Products · Science · Learn · Watch the documentary ».
- **Articles (« Learn ») :**
  - des catégories (Nutrition, Gut Health…) ;
  - « Updated 19 May 2025 » mis en avant ;
  - « Written by ZOE Editorial Staff » ;
  - les boutons de partage avant le texte ;
  - un titre en serif.
- **Page de l'app :** « Feel healthier. In weeks. », puis un QR code pour l'installer depuis l'ordinateur.

**À retenir :**
- Le meilleur modèle du double usage app + média. La science y est une rubrique de navigation à part entière.
- **La date de mise à jour est affichée avant la date de publication.**
- Le QR code sur ordinateur est une vraie bonne idée pour une app mobile. Il peut être généré en SVG local, sans service tiers.
- La signature collective assumée (« Editorial Staff ») est une solution honnête quand il n'y a pas d'auteur nommé.
- À éviter : la promotion commerciale (« Black Friday 25 % ») qui envahit tout, y compris les articles.

## Côté média

### National Geographic
- **Composition :** fond noir, filet jaune (le cadre de la marque), photographies plein cadre.
- **Titres :** sans-serif grasse en capitales sur les ouvertures ; serif pour le texte des articles.
- **Articles :** une ouverture immersive, avec la photo en fond et le titre posé dessus. Les légendes portent un petit carré jaune.
- **Rubriques :** des blocs (« Animals », « Latest stories ») avec un titre centré et un filet jaune dessous.

**À retenir :**
- **Un seul signe graphique** (le cadre jaune) rend tout reconnaissable. Pour Madeleine, ce peut être la coquille ou fenêtre madeleine, le filet, ou l'encre chocolat sur crème.
- La photo pleine page suppose des photos irréprochables. Sans banque d'images, c'est le point faible de la direction B.

### Bon Appétit
- **Composition :** logo en serif minuscule, navigation en petites capitales sur fond noir. Titres en sans-serif condensée grasse (« NEWEST RECIPES », « EASY WEEKNIGHT DINNERS ») et carrousels de recettes par thème.
- **Recettes :** un titre énorme et condensé, le chapô en serif, puis « 45 minutes • 5 ★ ».
- **Appel à l'app :** une bannière fine en haut (« The New Bon Appétit App is Here — Download the App Now »).

**À retenir :**
- Regrouper les recettes par moment (« dîners rapides de novembre ») plutôt que par ingrédient : c'est exactement la logique de l'app Madeleine.
- La bannière fine pour l'app est discrète et efficace.
- À éviter : les notes en étoiles. Madeleine n'a pas d'avis vérifiés, et le contrôle `check_site.py` interdit déjà `Review` et `AggregateRating`.

### Serious Eats
- **Composition :** blanc, logo turquoise, sans-serif humaniste. Une colonne « The Latest » à droite de l'article principal.
- **Preuves :**
  - « Good Cooks Know How. Great Cooks Know Why. » ;
  - des compteurs (« 7 000+ recettes testées »).
- **Rubrique « Food Science »** et articles d'équipement : « testé », « on a essayé », toujours signés.
- La publicité (« Advertisement ») coupe le texte.

**À retenir :**
- **Le « pourquoi » comme promesse éditoriale**, très proche de « la science de l'assiette, vérifiée ».
- La rubrique science existe en tant que telle.
- Des preuves de méthode plutôt que des adjectifs.
- Ne jamais écrire « testé » sans test réel : c'est déjà la règle des comparatifs.

### BBC Good Food *(non capturé, voir plus haut)*
D'après sa structure connue :
- de grandes collections thématiques (« Healthy dinner recipes ») ;
- des fiches recettes très normalisées (temps, difficulté, portions, valeurs nutritionnelles par portion) ;
- une rubrique « Health » relue par des diététiciens nommés.

**À retenir :**
- La fiche recette doit être **parfaitement régulière**, pour qu'un moteur automatique la remplisse sans dériver.
- Les valeurs nutritionnelles viennent du catalogue de l'app : à afficher seulement si elles sont calculées sur une source fiable.

### NYT Cooking
- **Composition :** blanc, serif « Cheltenham » pour les titres, filets fins noirs entre les sections (« LATEST ARTICLES »), étiquettes rouges en capitales (« RECIPE OF THE DAY »).
- **Mobile :** une seule colonne, une grande photo, le titre en serif.
- **Articles :** titre court en serif, chapô, date de publication et de mise à jour, puis des photos larges entre les étapes.

**À retenir :**
- La rigueur : un seul serif, des filets, de l'air, aucun dégradé ni ombre. C'est la référence de crédibilité.
- **L'étiquette de rubrique comme seule couleur forte** de la page.
- Le bouton d'enregistrement posé sur la photo de recette. Équivalent Madeleine : « Ajouter à ma semaine » dans l'app.

## Synthèse : les pratiques retenues

| Sujet | Pratique | Inspirée de |
|---|---|---|
| Double identité | App et magazine dans le **même menu**, dès le premier écran | ZOE, Yuka |
| Signe distinctif | **Un seul** élément graphique propre, répété partout | National Geographic (cadre), NYT (filets) |
| Typographie | Une serif de caractère pour le média, une sans-serif ronde pour l'app (Nunito, déjà celle de l'app) | NYT, Yuka |
| Couleur | Peu de couleurs, une couleur forte par rubrique | NYT (étiquette), Headspace (aplats) |
| Article | Rubrique, titre, chapô, signature, **mise à jour puis publication**, durée, sommaire, sources | ZOE, Headspace, Serious Eats |
| Confiance | Méthode affichée, « pourquoi » expliqué, indépendance, pas de faux avis | Serious Eats, Yuka |
| Recettes | Fiches normalisées et collections par moment de la semaine | BBC Good Food, Bon Appétit |
| Conversion | Une action unique, des badges de stores, un QR code sur ordinateur, une promotion **dans le sujet** de l'article | ZOE, Yuka, Bon Appétit |
| À éviter | Bannières de cookies (Madeleine n'en a pas besoin), offres limitées, notes en étoiles, publicité dans le texte | NatGeo, Headspace, Serious Eats |

## Ce qui sera propre à Madeleine

1. **L'encre chocolat sur papier crème** : les couleurs de la charte de l'app, qui ne sont celles d'aucun concurrent.
2. **Le logo manuscrit et la mascotte cuisinière**, qui agit (elle tient la cuillère, elle signe la lettre) au lieu de décorer.
3. **La preuve par la source** : appels de note numérotés, extraits originaux, « ce que l'étude ne dit pas ». C'est déjà le cœur des carrousels.
4. **La forme madeleine** (direction C) ou **la planche annotée** (direction A), comme signature visuelle.
