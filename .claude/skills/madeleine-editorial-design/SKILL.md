---
name: madeleine-editorial-design
description: Mise en page éditoriale du magazine Madeleine de Goût — gabarits par type de contenu (actualité, vulgarisation scientifique, dossier, guide pratique, recette, infographie), blocs obligatoires, sources, images, attribution. À charger pour créer, modifier ou publier automatiquement un article, une recette ou une page de rubrique.
---

# Design éditorial du magazine

Un article de Madeleine de Goût doit pouvoir se lire comme une page de magazine professionnel. Il doit aussi pouvoir être **produit automatiquement sans dégrader la mise en page**.

Le principe : **le contenu arrive en données structurées ; un seul générateur écrit le HTML.**

Références :
- `docs/refonte/ARCHITECTURE.md` : gabarits, URL, moteur ;
- `DESIGN.md` §4 : composants ;
- gabarit article généré par `scripts/site/construire.py` à partir de `scripts/site/articles_magazine.py` (un article = un dictionnaire de blocs et de sources) ; `scripts/build_site.py` produit les pages publiques.

## Anatomie commune (dans cet ordre)

1. Fil d'Ariane : Accueil / Le magazine / Rubrique.
2. Étiquette de rubrique + type de contenu.
3. **Titre** : 90 caractères au maximum. Informatif, honnête, sans point d'exclamation ni question piège.
4. **Chapô** : 2 phrases, la réponse principale.
5. Signature : auteur réel nommé, ou « la rédaction de Madeleine de Goût », avec un lien vers la méthode éditoriale. **Jamais d'auteur inventé.**
6. Dates : « Publié le » et « Mis à jour le » (`<time datetime>`), et durée de lecture : nombre de mots ÷ 230, arrondi.
7. Image d'ouverture, avec légende et crédit. « Illustration générée par IA » si c'est le cas.
8. **L'essentiel** : 3 points au maximum.
9. Sommaire, s'il y a au moins 3 sections.
10. Corps : intertitres `h2` ; un appel de note `[S1]` après **chaque** affirmation factuelle.
11. Blocs selon le type (tableau ci-dessous).
12. Promotion contextuelle de l'app : **une seule**, après le corps du texte, liée au sujet.
13. Vos questions (`details`) → `FAQPage` si elles sont visibles.
14. Sources : liste numérotée avec auteurs, titre, revue, année, DOI ou URL, date de consultation. Puis la phrase de méthode : outils d'IA utilisés, vérification humaine.
15. Partage : e-mail, WhatsApp, copier le lien. Aucun script tiers.
16. À lire aussi : 3 contenus.
17. Lettre d'information.

## Blocs par type

| Type | Obligatoire en plus | Interdit |
|---|---|---|
| Actualité | date de l'événement, source primaire | conclusion générale à partir d'une seule étude |
| Vulgarisation scientifique | encadré « C'est quoi ? », section **« Ce que l'étude ne dit pas »**, DOI vérifié (Crossref), modèle étudié (humain, animal, in vitro) | promesse santé, « guérit », « prévient » ; transformer une corrélation en cause |
| Dossier | sommaire, chapitres numérotés (vraie séquence), au moins 2 sources primaires | |
| Guide pratique | « Ce que vous aurez à la fin », étapes numérotées, exemple concret, document téléchargeable si utile | temps ou prix non mesurés ou non datés |
| Recette | temps (préparation, cuisson), portions, ingrédients avec quantités, étapes, lien « Ajouter dans l'app » ; `Recipe` en JSON-LD | note, étoiles, avis ; valeurs nutritionnelles non calculées |
| Infographie | **un `<table>` accessible** avec les données, la source, l'unité | graphique sans tableau ; échelle tronquée ; valeur non sourcée |

## Règles de vérité (alignées sur l'usine éditoriale)

- Chaque affirmation factuelle a sa source **et** un extrait mot pour mot conservé dans les données. Si une phrase n'est pas justifiable, on la retire.
- Dire ce que l'étude ne prouve pas : souris ou humain, corrélation ou cause, taille de l'échantillon, pays.
- Citation : traduction fidèle, texte original en `lang="en"` et source.
- Jamais de faux auteur, de faux avis, de faux témoignage, de faux chiffre ni de fausse référence.

## Images

Voir `DESIGN.md` §5 :
- capture réelle de l'app ou photo ;
- image IA signalée, sans texte ni marque ;
- WebP, `srcset`, `alt` utile.

## Contrôle avant publication

1. Lancer le générateur, puis `python3 scripts/build_sitemap.py` et `python3 scripts/check_site.py`.
2. Utiliser le skill `madeleine-visual-quality-assurance` sur la page et sur la page de rubrique.
3. Relire : titre ≤ 90 caractères ; chapô en 2 phrases ; pas de bloc vide ; pas de mot coupé dans le titre à 320 px.
