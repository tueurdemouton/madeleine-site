---
name: madeleine-conversion
description: Faire découvrir et installer l'application Madeleine de Goût depuis le site sans nuire à la crédibilité du magazine — appels à l'action, encart application, promotion contextuelle dans les articles, page de téléchargement, lettre d'information, preuves honnêtes. À charger pour toute page qui présente l'app, tout bouton d'installation ou toute modification de /telecharger.html.
---

# Conversion — de la lecture à l'application

**Objectif** : qu'un lecteur du magazine comprenne en quelques secondes ce que fait l'app pour **son** foyer, et puisse l'installer en deux gestes, sans jamais avoir l'impression de lire une publicité.

## Le parcours

```
Article ou accueil ──► encart ou promotion contextuelle ──► /telecharger.html ──► Android (APK) ou iPhone (TestFlight)
                    └─► /application/ (détail des fonctions) ─┘
```

- **`/telecharger.html` est la destination unique de tous les boutons d'installation.** L'URL est figée (partagée sur WhatsApp).
  - Elle place en premier le parcours du téléphone détecté, sans redirection.
  - Les deux parcours restent accessibles, y compris sans JavaScript.
  - Ne pas casser ce comportement (`download.js`).
- Sur ordinateur, proposer un **QR code** vers `/telecharger.html`, généré en SVG local et non par un service tiers, plutôt que des badges inutiles sur un PC.

## Règles des appels à l'action

- **Une action principale par écran.** Libellé = verbe + objet, et ce qui se passe vraiment :
  - « Essayer gratuitement », seulement si l'app est gratuite ;
  - « Télécharger l'app » ;
  - « Découvrir l'application ».
- Le bouton « Télécharger l'app » est **toujours visible dans l'en-tête**, mobile compris.
- Sous le bouton, dire la vérité : « Bêta ouverte sur Android et iPhone ». Pas de fausse urgence (« plus que 3 places »), pas de compte à rebours.

## La promotion dans les contenus

- **Une seule par article**, après le corps du texte, **liée au sujet**. Par exemple :
  - article sur la variété alimentaire → « Varier les dîners sans y passer la soirée » ;
  - article sur les restes → la fonction « frigo » ;
  - article sur le budget → la liste de courses.
- Elle décrit ce que fait l'app, et non une promesse de résultat (« vous mangerez plus sainement » est interdit).
- Jamais au milieu d'un passage scientifique. Jamais en fenêtre surgissante. Jamais avant que l'article ait répondu à la question.

## Les preuves (seulement si elles sont vraies)

Les preuves acceptées :
- les **captures réelles** de la bêta, légendées ;
- les faits vérifiables sur la confidentialité :
  - aucun traceur ni publicité sur le site ;
  - la politique de confidentialité ;
- la méthode : comparatifs sourcés, articles vérifiés.

Les preuves interdites :
- nombre d'utilisateurs, notes en étoiles, témoignages ou logos de presse, **tant qu'ils ne sont pas réels et documentés** ;
- un « temps gagné » non mesuré.

## Lettre d'information

- Tant que rien d'autre n'est décidé, c'est un lien `mailto:` (« S'inscrire par e-mail »), car la CSP interdit l'envoi de formulaires.
- Un service d'envoi demande **l'accord explicite de l'utilisateur** : coût, sous-traitant, mise à jour de la politique de confidentialité (voir `docs/refonte/ARCHITECTURE.md`).

## Mesurer sans pister

Aucun outil de mesure tiers sur le site. Pour suivre l'effet d'une page, utiliser des sources sans traceur :
- les requêtes et clics dans Search Console ;
- les installations TestFlight ;
- les téléchargements de l'APK.

Toute proposition d'outil de mesure passe par l'utilisateur.
