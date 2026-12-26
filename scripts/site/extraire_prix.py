#!/usr/bin/env python3
"""Reprend le prix estimé de chaque recette du site et son régime « sans gluten » (à lancer à la main, jamais par la CI).

Lecture seule dans la base de l'application : rien n'est recalculé ici, le site montre les mêmes estimations que l'app
(Open Prices, services/recipe_cost.py). Une recette sans prix connu est absente du fichier : son prix n'est pas deviné.
Usage, depuis Meal-App : venv/bin/python /chemin/vers/le/site/scripts/site/extraire_prix.py
"""
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from sqlalchemy import text  # noqa: E402

from database import engine  # noqa: E402

ICI = Path(__file__).parent


async def main() -> None:
    recettes = json.loads((ICI / 'recettes-catalogue.json').read_text(encoding='utf-8'))['recettes']
    par_cle = {r['recipe_key']: r for r in recettes}
    async with engine.connect() as c:
        await c.execute(text('SET TRANSACTION READ ONLY'))
        jour = (await c.execute(text('SELECT max(computed_at) FROM ingredient_prices'))).scalar_one()
        lignes = (await c.execute(text(
            'SELECT recipe_key, content_version, servings, diet_tags, estimated_cost_low_eur AS bas, estimated_cost_eur AS milieu, '
            'estimated_cost_high_eur AS haut FROM recipes WHERE recipe_key = ANY(:cles)'), {'cles': list(par_cle)})).mappings().all()
    await engine.dispose()
    prix = {}
    for l in lignes:
        r = par_cle[l['recipe_key']]
        if l['milieu'] is None:
            continue
        if (l['content_version'], l['servings']) != (r['content_version'], r['servings']):
            raise SystemExit(f'{r["image"]} : la fiche du site et la base n’ont pas la même version')
        prix[r['image']] = {'bas': float(l['bas']), 'milieu': float(l['milieu']), 'haut': float(l['haut']), 'sans_gluten': 'gluten_free' in l['diet_tags']}
    (ICI / 'prix-recettes.json').write_text(json.dumps(
        {'calcule_le': jour.date().isoformat(), 'recettes': dict(sorted(prix.items()))}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'{len(prix)} recettes avec un prix, {len(recettes) - len(prix)} sans prix')


asyncio.run(main())
