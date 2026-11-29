# Audit du site actuel — 29 novembre 2026

Branche `refonte/identite-media`, état de `main` au commit `1823037`. Aucune page publique n'a été modifiée pour cet audit.

**Méthode**
- Lecture de tout le code : 20 pages HTML, `style.css`, `design.css`, 4 scripts JS et les générateurs Python.
- Rendu réel avec Playwright (`scripts/qa/rendu.py`) :
  - Chromium et WebKit ;
  - quatre formats : 320 px, 390 px, 820 px et 1440 px ;
  - captures « premier écran » et « page entière » ;
  - audit axe-core WCAG 2.2 AA ;
  - LCP et CLS mesurés dans Chromium.
- Audit indépendant du code par ChatGPT (Codex), en lecture seule.

Les captures sont dans [captures/avant/](captures/avant/). La série complète (environ 160 images) reste en local dans `preview/qa/avant/`, qui n'est pas versionné.

## En bref

Le site est **techniquement sain** :
- CSP stricte, aucun traceur ;
- axe-core ne relève aucune violation sur les pages auditées ;
- pas de débordement horizontal ;
- LCP mesuré sous 200 ms en local et CLS à 0 ;
- données structurées sérieuses sur les comparatifs.

Ses faiblesses sont celles d'**une page produit qui a grandi par couches**. Il n'a pas encore d'identité propre, et pas encore la structure d'un média. On y voit une application en bêta avec quelques guides, pas « une marque qui publie ».

## 1. Incohérences graphiques

| Constat | Où | Gravité |
|---|---|---|
| **La palette du site n'est pas celle de l'app** (voir le tableau ci-dessous). Le visiteur qui installe l'app change d'univers. | `design.css:3-13`, `Palette.kt` | Élevée |
| **Deux familles de titres.** L'accueil et les comparatifs utilisent Georgia, une police système : sur Android elle est remplacée par une autre serif, donc le rendu change selon l'appareil. Les guides utilisent Nunito. | `design.css:13`, `style.css:24` | Élevée |
| **Deux feuilles de style qui se surchargent** : `design.css` réécrit les variables, l'en-tête, les boutons et la navigation de `style.css`. On compte 93 couleurs, 28 rayons de bordure et 76 tailles de police distincts (ChatGPT). | `style.css`, `design.css` | Moyenne |
| **Boutons tantôt en pilule (999 px), tantôt à 14 px de rayon** ; cartes à 24 ou 30 px de rayon, avec ombres variables. | `style.css:38`, `design.css:25` | Moyenne |
| **Mascotte utilisée comme un autocollant.** Elle mord sur le texte « Exemples de préférences à renseigner » en mobile, dont la fin est masquée. | accueil, carte « Une table, plusieurs goûts » | Moyenne |
| Texte courant en Nunito 600, liens en 800 : la page paraît « grasse » et la hiérarchie se tasse. | `style.css:24-25` | Faible |

Écarts de couleur entre le site et l'app :

| Rôle | Site | App (charte) |
|---|---|---|
| Couleur principale | violet `#654b86` | lavande `#8B7CC7` |
| Encre (texte) | prune `#302333` | chocolat `#3E2A1B` |
| Fond | blanc cassé `#fffdf9` | crème `#FFF8E9` |

## 2. Éléments trop génériques (effet « généré »)

- **Un surtitre en capitales espacées au-dessus de chaque titre** : « La vraie vie entre dans le menu », « Ouvrons Madeleine », « Avant de passer à table »… Douze occurrences sur l'accueil.
- **Un mot ou un vers coloré en italique dans les titres** (« *À chacun ses goûts.* », « aux goûts *différents.* »).
- **Des cartes arrondies teintées partout**, avec trois fonds pastel différents dans une même rangée.
- **Une bande de trois arguments cochés (✓)** sous le premier écran.
- **Des métadonnées liées par des points médians** (« Android en accès direct · iPhone avec TestFlight »).
- **Une composition de premier écran** (téléphone incliné, assiette ronde inclinée, étiquette blanche, arche lavande) qui ressemble aux gabarits de « landing page » d'app.

## 3. Hiérarchie visuelle

- **L'accueil empile 8 sections de poids égal**, toutes du même modèle : surtitre, grand titre serif sur deux lignes, paragraphe. Rien ne dit ce qui compte le plus.
- **La page fait 8 100 px de haut sur mobile**, soit environ 10 écrans. Les comparatifs y occupent à eux seuls 3 écrans de cartes sombres.
- **Le guide ressemble à un billet de blog** : titre en Nunito, sommaire, encadré lavande. Rien ne le distingue d'un article de documentation.

## 4. Navigation

- Trois entrées seulement : « L'application », « Guides & menus » et « Comparatifs ». **Il n'existe ni magazine, ni recettes, ni « À propos »**.
- Le premier lien du menu, « L'application », pointe vers l'accueil, et l'accueil porte `aria-current`. Le site n'a donc pas de page application distincte.
- Sur mobile, les trois entrées passent sur une seconde ligne sous le logo. C'est simple et lisible, mais cela ne tiendra pas avec 6 rubriques.
- La recherche n'existe que dans les comparatifs (filtre sur les 13 services).

## 5. Mobile

- Aucun débordement horizontal à 320, 390 et 820 px (Chromium et WebKit).
- Cibles tactiles : les liens en ligne dans les comparatifs (Jow, HelloFresh…) mesurent 20 px de haut. C'est accepté pour des liens dans un paragraphe, mais limite pour la rangée « Voir le tableau d'ensemble » (22 px).
- La mascotte recouvre du texte dans la première carte (voir 1).
- Les longues sections sombres, comme les comparatifs, fatiguent sur petit écran.

## 6. Crédibilité professionnelle

- **Pas de mentions légales.** Elles sont obligatoires pour un éditeur en ligne en France (LCEN, article 6-III) : nom ou raison sociale, adresse, directeur de la publication, hébergeur (GitHub Pages).
  - **À fournir par vous** : je n'invente aucune de ces informations.
- **Pas de page « À propos »** ni de méthode éditoriale générale. Celle des comparatifs existe (`/comparatifs/methode/`) et elle est bonne.
- **Signature « Madeleine de Goût » sans page derrière.** Il n'y a ni page auteur, ni rédaction présentée. Les contenus sont préparés avec des outils d'IA (usine éditoriale) : il faut le dire clairement, comme le font déjà les carrousels.
- **Visuels du catalogue générés par IA** : ils sont correctement signalés, mais il n'existe aucune photographie réelle. Pour un média, la politique photo est à définir (voir DESIGN.md).
- **Domaine en HTTP sans redirection** : README, contrôle du 7 novembre. L'option « Enforce HTTPS » de GitHub Pages reste peut-être à activer.

## 7. Opportunités de conversion

- **L'action principale est « Essayer la bêta »** : honnête, mais vague. Il manque :
  - le bénéfice concret (« vos dîners de la semaine en 2 minutes » ne peut être écrit que si c'est mesuré) ;
  - la gratuité, si elle est réelle ;
  - les plateformes, en icônes.
- **Aucune promotion contextuelle de l'app dans les contenus.** Les guides finissent par un encadré générique.
- **Pas de lettre d'information.** C'est le canal principal d'un média. Contrainte : la CSP interdit `form-action` et `connect-src` (voir ARCHITECTURE.md).
- **La page `telecharger.html` est la meilleure page du site** : elle détecte le téléphone et propose deux parcours. C'est elle que l'on partage sur WhatsApp. Elle doit rester à cette URL.

## 8. Référencement et performance

**SEO**
- Bon socle : URL canoniques, Open Graph, sitemap contrôlé par la CI, JSON-LD autorisé par empreinte SHA-256.
- Manque :
  - `MobileApplication` : l'app n'est décrite nulle part en données structurées ;
  - `dateModified`, `image` et `publisher` sur le guide (microdonnées incomplètes) ;
  - `lastmod` dans le sitemap ;
  - un flux RSS ou Atom ;
  - une image Open Graph propre à chaque page (une seule image générique aujourd'hui).
- **Maillage interne** : correct entre les comparatifs, mais pauvre depuis et vers le guide, et sans pages de rubrique.

**Performance**
- 55 Ko de CSS bloquants. Ils seront ramenés à une seule feuille.
- Une police de 38 Ko. Un seul `fetchpriority="high"`.
- Mesures en local : sur l'accueil mobile, LCP de 196 ms (le titre) et CLS de 0, pour 337 Ko et 10 requêtes. Les comparatifs pèsent 140 Ko.
- Point d'attention : `madeleine-de-gout.apk` (76 Mo) est versionné à la racine du dépôt. Chaque nouvelle version alourdit l'historique Git. Le servir depuis une release GitHub garderait l'URL publique par une redirection… mais GitHub Pages ne sait pas rediriger. **À discuter avant d'y toucher** : l'URL est partagée.

**Accessibilité**
- axe-core 4.14 (WCAG 2.2 AA) : **aucune violation** sur les 8 pages auditées.
- Contrastes de texte : tous au-dessus de 4,5:1 (ChatGPT les a calculés un par un).
- Un défaut : l'anneau de focus violet `#654b86` sur les cartes sombres `#302333` fait **2,05:1**, sous le seuil de 3:1 (`design.css:180-184`).

## 9. Ce qu'il faut garder

- La sécurité :
  - CSP par page, sans `unsafe-inline` ;
  - aucune ressource tierce ;
  - `no-referrer` ;
  - contrôle en CI.
- Toutes les URL publiques (20 dans le sitemap), en particulier `/telecharger.html`.
- Les comparatifs : la méthode, les sources, les tableaux accessibles et la génération reproductible.
- Le fonctionnement sans JavaScript.
- Le ton : vouvoiement, honnêteté sur la bêta et sur les images générées.

## Note sur l'outillage

Dans WebKit, Playwright signale « Refused to apply a stylesheet » sur chaque page. Ce n'est pas un défaut du site : c'est la feuille que Playwright injecte pour masquer le curseur pendant les captures, et la CSP la bloque. Chromium contourne la CSP par le protocole DevTools et ne l'affiche pas.
