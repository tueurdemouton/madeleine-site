---
name: madeleine-brand-identity
description: Identité de marque de Madeleine de Goût (application de menus familiaux et magazine sur l'alimentation) — palette de la charte, logo, mascotte, ton, interdits. À charger avant toute création ou modification visuelle ou rédactionnelle du site madeleine-de-gout.com, d'un article, d'une image ou d'un texte de marque.
---

# Identité de Madeleine de Goût

Madeleine de Goût, c'est **une marque avec deux faces** :
- **l'application**, qui organise les dîners de la semaine d'un foyer : les goûts de chacun, le frigo, une liste de courses par rayon ;
- **le magazine**, qui parle d'alimentation, de cuisine, de nutrition et de science, toujours sourcé.

Le visiteur doit comprendre les deux dès le premier écran.

La référence détaillée est `DESIGN.md`, à la racine du dépôt. Ce skill en donne l'essentiel et les réflexes.

## Les éléments de marque (ne jamais les réinventer)

| Élément | Fichier | Règles |
|---|---|---|
| Logo manuscrit chocolat + cœur lavande | `images/logo.webp` (738×160) | Ne pas le redessiner ni le recolorer, sauf la version crème sur fond chocolat (provisoire, retirée avec les maquettes : à refaire depuis le fichier source). Largeur minimale de 8,5rem. |
| Mascotte : la madeleine jaune de l'app, animée | `mascotte.js`, images fixes dans `images/madeleine/` | Elle **agit** (compose le menu, réagit au toucher, accompagne l'app). L'ancien lapin n'est plus utilisé. Jamais posée sur du texte, jamais déformée, jamais plus d'une fois par écran. |
| Icône | `images/icon-192.png`, `favicon.ico` | Déclarée sur l'accueil pour Google (voir README). |
| Palette de la charte | `DESIGN.md` §1 | Sept couleurs de l'app + teintes « encre » dérivées pour le contraste. **Aucune autre couleur.** |
| Polices | `fonts/` | Fraunces (média) et Nunito (app, interface). Aucune troisième famille. |

## La palette en une ligne

Crème `#FFF8E9` · chocolat `#3E2A1B` · lavande `#8B7CC7` · lilas `#CD8DF8` · pervenche `#A7B7E8` · caramel `#E6B668` · beurre `#FCD88B`.

Pour le texte et les liens, `--lavande-encre #5845A2`. La lavande pure ne porte **jamais** de texte courant (3,4 à 3,7:1).

## Le ton

- **Vouvoiement** sur le site. Le tutoiement est réservé aux carrousels Instagram du Labo de l'Assiette.
- Chaleureux et concret, phrases courtes. Donner la réponse utile d'abord ; l'app vient ensuite, en douceur.
- Honnête : l'app est **en bêta** ; les images générées sont signalées comme telles ; les exemples fictifs sont présentés comme des exemples.
- Interdits :
  - promesses de santé, régimes, « aliments miracles » ;
  - accroches alarmistes ;
  - faux chiffres, faux avis, faux auteurs ;
  - « testé » sans test réel ;
  - une maquette présentée comme une capture.

## Cohérence avec les carrousels

L'usine éditoriale (`~/Developer/usine-editoriale/direction-artistique/`) a trois directions pour Instagram : A Cahier, B Grand Format, C Gourmand. **La direction du site et celle des carrousels doivent être la même.** Le choix de l'utilisateur vaut pour les deux.

## Avant de livrer

1. Les couleurs viennent-elles toutes de `DESIGN.md` §1 ?
2. Le logo et la mascotte sont-ils intacts et lisibles ?
3. Un visiteur comprend-il, sur ce seul écran, qu'il existe une application **et** un magazine ?
4. Le texte respecte-t-il le ton et les interdits ?
