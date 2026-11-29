---
name: madeleine-design-system
description: Design system du site Madeleine de Goût — jetons (couleurs, typographie, espacements, grille), composants et leurs classes, règles responsive, CSP sans style en ligne. À charger avant d'écrire ou de modifier du HTML ou du CSS dans madeleine-site, d'ajouter un composant ou une page.
---

# Design system de Madeleine de Goût

**La source de vérité est `DESIGN.md`** (racine du dépôt). Le lire en entier avant de modifier du CSS. Ce skill donne la marche à suivre.

## Contraintes techniques non négociables

Elles sont vérifiées par `scripts/check_site.py` et la CI :
- **CSP en balise meta sur chaque page** :
  - aucun attribut `style`, aucune balise `<style>` ni `<script>` en ligne (sauf JSON-LD autorisé par empreinte) ;
  - aucune ressource externe : police, image, CSS et JS sont servis depuis le site ;
  - ni `form`, ni `iframe`, ni connexion réseau.
- Une valeur dynamique, comme la largeur d'une barre d'infographie, passe par un **attribut de données** et une règle CSS (`[data-valeur="n"]{--valeur:n%}`), jamais par `style=""`.
- Le site fonctionne sans JavaScript. Le menu mobile est un `<details>`.
- Une seule feuille de styles commune à terme. Aujourd'hui, `style.css` et `design.css` se surchargent : c'est une dette relevée à l'audit, ne pas l'aggraver.

## Marche à suivre

1. **Chercher le composant existant** dans `DESIGN.md` §4. En créer un nouveau seulement si aucun ne convient. Le documenter alors dans `DESIGN.md`, dans la même modification.
2. **N'utiliser que les jetons** :
   - couleurs `--creme`, `--chocolat`, `--lavande-encre`… ;
   - espacements `0.25 · 0.5 · 0.75 · 1 · 1.5 · 2 · 2.5 · 3 · 4 · 6 rem` ;
   - tailles `--t-*` ;
   - `--mesure`, `--page`, `--goutiere`.
   Une valeur en dur (`#654b86`, `margin: 37px`) est un défaut.
3. **Mobile d'abord.** Points de rupture `min-width: 48rem` et `64rem` seulement.
4. **Rayons et ombres** : ceux de la direction retenue (`DESIGN.md` §10), pas d'autres. Pas d'ombre portée décorative.
5. **Spécificité** : sélecteurs d'une classe. Pas de sélecteurs d'éléments globaux qui écrasent un composant (`section p { }`). Pas de `!important`, sauf dans la couche « socle » commentée.
6. **Vérifier** avec le skill `madeleine-visual-quality-assurance` (rendu Playwright sur 4 formats + axe).

## Typographie : rappels rapides

- Titres : Fraunces (axes selon la direction). Interface, boutons et métadonnées : Nunito 600–800.
- Texte de lecture : 18–19 px, interligne de 1,6 à 1,7, 80 caractères au maximum par ligne.
- Minimum absolu de 13 px (légendes, crédits).
- Jamais de capitales pour un libellé. Jamais un mot isolé coloré ou en italique dans un titre.

## Interdits visuels (relevés à l'audit)

- Surtitre décoratif au-dessus de chaque section.
- « A · B · C » en métadonnées.
- « → » ajouté aux liens.
- Cartes identiques arrondies avec ombre.
- Dégradés décoratifs.
- Numéros 01/02/03 hors d'une vraie séquence.
- Apparitions animées au défilement.

## Quand la direction artistique change

Le choix entre A, B et C (`docs/refonte/DIRECTIONS.md`) fixe les valeurs du §10 de `DESIGN.md`. **Ne jamais mélanger deux directions sur une même page.**
