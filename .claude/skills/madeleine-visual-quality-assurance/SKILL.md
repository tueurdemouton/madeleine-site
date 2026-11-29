---
name: madeleine-visual-quality-assurance
description: Contrôle qualité visuel et fonctionnel du site Madeleine de Goût avec Playwright — rendu réel sur 4 formats et 2 moteurs, captures, axe-core WCAG 2.2, LCP/CLS, débordements, images, analyse visuelle et correction. À lancer après toute modification de HTML/CSS/JS, toute nouvelle page ou tout article publié automatiquement ; une page n'est pas terminée tant que ce contrôle n'est pas passé.
---

# Contrôle qualité visuel

**Une page n'est pas terminée parce que le code est valide.** Elle l'est quand ses captures ont été regardées, comparées à la direction artistique et corrigées.

## Les outils (déjà installés)

- `scripts/qa/rendu.py` (Playwright 1.65.2, lancé par `uv`). Il ne passe pas par un serveur : les requêtes vers `https://madeleine-de-gout.com` sont servies depuis le dossier local, avec la CSP réelle et sans réseau. Toute requête externe est bloquée et signalée.
- `python3 scripts/check_site.py` : CSP, liens, ancres, canoniques, JSON-LD, sitemap.
- Les navigateurs Chromium et WebKit de Playwright sont installés. Si une mise à jour les retire :
  ```sh
  uv run --with playwright==1.65.2 playwright install chromium webkit
  ```
- Les skills officiels `webapp-testing` et `frontend-design` (dans `.claude/skills/`).

## La procédure

1. **Contrôle statique** :
   ```sh
   python3 scripts/check_site.py
   ```
2. **Rendu** des pages touchées et d'une page voisine non touchée, pour détecter les régressions :
   ```sh
   uv run scripts/qa/rendu.py --sortie preview/qa/<sujet> \
     --pages /chemin/ /autre/ --formats mobile-320 mobile tablette ordinateur \
     --moteurs chromium webkit --premier-ecran --a11y
   ```
   - Ajouter `--sans-js` si la page a du JavaScript.
   - Ajouter `--sombre` si un thème sombre existe.
   - Sans `--pages`, tout le sitemap est rendu (une dizaine de minutes).
3. **Lire le rapport** (`rapport.json` et la sortie console). Zéro tolérance pour :
   - un défilement horizontal ;
   - une image non chargée et visible ;
   - un nombre de `h1` différent de 1 ;
   - une violation axe ;
   - un message d'erreur console (voir l'exception WebKit plus bas) ;
   - CLS > 0,1 ;
   - LCP > 2,5 s.
4. **Regarder les captures, vraiment.** Ouvrir le premier écran de chaque format, puis la page entière. Pour une page longue, la découper en colonnes pour la voir d'un coup d'œil (planche contact).
5. **Grille d'analyse visuelle** :
   - [ ] On comprend en 3 secondes ce qu'est la page et qu'il existe une app **et** un magazine.
   - [ ] Une seule action principale visible ; le bouton « Télécharger l'app » est dans l'en-tête.
   - [ ] Une hiérarchie nette : un élément domine, le reste est calme.
   - [ ] Aucune couleur hors charte ; pas de texte sur la lavande pure.
   - [ ] Typographie : Fraunces et Nunito seulement ; lignes de 80 caractères au plus ; aucun titre avec un mot isolé coloré ; pas de veuve d'un mot dans les grands titres.
   - [ ] Aucun texte recouvert (mascotte, téléphone, pastille) ; aucun texte coupé.
   - [ ] Les images sont nettes, bien cadrées, légendées ; les images IA sont signalées ; aucune maquette ne passe pour une capture.
   - [ ] Le rythme vertical est régulier (espacements de l'échelle) ; les marges sont alignées entre les sections.
   - [ ] Mobile 320 px : rien ne déborde ; le bouton de l'en-tête tient ou passe sur deux lignes proprement.
   - [ ] La page est conforme à la direction retenue (`DESIGN.md` §10), sans mélange avec une autre.
   - [ ] La liste des interdits de `DESIGN.md` §9 est respectée.
6. **Corriger, relancer, recomparer** jusqu'à ce que tout passe. Garder les captures « avant » et « après » dans `preview/qa/` (non versionné). En verser une sélection dans `docs/refonte/captures/` quand c'est une étape importante.
7. **Fonctionnel** :
   - le menu `<details>` s'ouvre au clavier ;
   - les ancres du sommaire mènent à la bonne section ;
   - les liens d'installation vont à `/telecharger.html` ;
   - `/telecharger.html` garde ses deux parcours, avec et sans JavaScript.

## Pièges connus

- Dans WebKit, Playwright signale « Refused to apply a stylesheet » : c'est sa propre feuille de capture, bloquée par la CSP. Ce n'est pas un défaut du site.
- Avec l'option `--a11y`, la CSP est contournée pour injecter axe-core. Les captures « avec CSP réelle » sont donc celles d'un lancement sans `--a11y`.
- Les images en `loading="lazy"` d'un carrousel horizontal restent « non chargées » tant qu'on ne fait pas défiler latéralement : à vérifier à l'œil.
- Si un rendu reste bloqué, le Mac s'est peut-être mis en veille. Les délais du script coupent au bout de 45 s par action.

## Pour le moteur éditorial

Chaque article publié automatiquement passe les étapes 1 à 3 **sans intervention**. Un échec bloque la publication. L'étape 5 est faite sur un échantillon chaque semaine, et à chaque nouveau gabarit.
