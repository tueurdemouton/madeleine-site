# Outils et skills — ce qui a été évalué et installé (29 novembre 2026)

Critères :
- provenance identifiable ;
- licence ;
- code relu avant installation ;
- aucune exécution de code téléchargé sans vérification ;
- aucun service payant ;
- rien n'est chargé chez les visiteurs du site.

## Installés dans le projet

| Outil | Provenance | Version / empreinte | Où | Vérification |
|---|---|---|---|---|
| Skill **frontend-design** | dépôt officiel Anthropic, https://github.com/anthropics/skills | commit `e4bb5d9` (16 nov. 2026), Apache 2.0 | `.claude/skills/frontend-design/` | SKILL.md relu en entier : uniquement des consignes de conception, aucun script, aucun appel réseau |
| Skill **webapp-testing** | même dépôt | même commit, Apache 2.0 | `.claude/skills/webapp-testing/` | `scripts/with_server.py` relu : lance des commandes locales que l'on fournit (`shell=True`) ; à n'utiliser qu'avec nos propres commandes |
| **Playwright** (Python) | Microsoft, PyPI | 1.65.2 (fixée dans `scripts/qa/rendu.py`, PEP 723) | environnement `uv` (hors dépôt) | navigateurs téléchargés depuis le CDN officiel de Playwright : Chromium et WebKit 27.2 |
| **axe-core** | Deque, registre npm | 4.14.1, **empreinte sha512 vérifiée** avant usage | `preview/.cache/` (non versionné) | le script refuse le fichier si l'empreinte diffère |
| **fontTools** | PyPI | 4.60.1 | à la demande via `uv` | sert seulement à réduire les polices |
| Polices Fraunces et Nunito | dépôt officiel Google Fonts, https://github.com/google/fonts | OFL 1.1 | `fonts/` (WOFF2 réduits au latin) | licences : `fonts/OFL.txt`, `fonts/OFL-Fraunces.txt` |

## Déjà disponibles dans Claude Code (rien à installer)

| Outil | Provenance | Usage ici |
|---|---|---|
| **skill-creator** | plugin officiel Anthropic (`anthropic-skills:skill-creator`) | création et évaluation des skills `madeleine-*` |
| **design:accessibility-review**, **design:design-critique**, **design:design-system** | plugin « design » officiel | revue d'accessibilité et critique, en complément d'axe |
| **ai-search-optimization** (GEO) | plugin « social-media-skills » déjà présent | principes GEO, repris et adaptés dans `madeleine-seo-geo` |
| Navigateur intégré (Claude Browser) | application Claude | vérification manuelle des pages |

## Évalués, non installés

| Outil | Raison |
|---|---|
| **Playwright MCP** (`@playwright/mcp` 0.0.86, Microsoft) | Fait double emploi avec `scripts/qa/rendu.py`, qui est reproductible et versionné, et avec le navigateur intégré. Une installation dans `.mcp.json` demanderait une approbation à chaque session. **À ajouter seulement si vous voulez piloter le navigateur en conversation.** |
| **Lighthouse** 13.6.0 (Google) | Gratuit et fiable, mais il exige un vrai serveur HTTP. Les mesures LCP et CLS de `rendu.py` couvrent le besoin actuel. Il pourra être lancé à la demande avec `npx lighthouse@13.6.0` sur une prévisualisation locale. |
| Skills communautaires « SEO », « UI/UX », « accessibilité » (dépôts GitHub de particuliers, places de marché non officielles) | Provenance et maintenance invérifiables. Un skill est un texte que l'agent **suit comme une consigne** : un skill malveillant ou maladroit est un risque d'injection. Leur contenu utile (règles WCAG, Schema.org, Core Web Vitals) vient de sources primaires (W3C, Google Search Central, schema.org), déjà reprises dans les skills `madeleine-*`. |

## Skills propres au projet

Dans `.claude/skills/` :

| Skill | Rôle |
|---|---|
| `madeleine-brand-identity` | palette, logo, mascotte, ton, interdits |
| `madeleine-design-system` | jetons, composants, règles CSS et CSP |
| `madeleine-editorial-design` | gabarits d'articles par type, blocs, règles de vérité |
| `madeleine-seo-geo` | métadonnées, JSON-LD et CSP, URL, maillage, GEO |
| `madeleine-conversion` | parcours vers l'app, appels à l'action, promotion contextuelle |
| `madeleine-visual-quality-assurance` | procédure Playwright + grille d'analyse visuelle |

Ils renvoient tous à `DESIGN.md` et `docs/refonte/ARCHITECTURE.md`. Une fois la direction choisie, mettre à jour `DESIGN.md` §10. Les skills n'ont alors pas à changer.
