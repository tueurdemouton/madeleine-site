#!/usr/bin/env python3
"""Reprend des recettes du catalogue de l'application pour le site (à lancer à la main, jamais par la CI).

Lit Meal-App/data/recipes/generated et ses images, écrit recettes-catalogue.json et images/plats/.
Rien n'est inventé ni réécrit : le site montre la recette telle qu'elle est dans l'application.
Demande Pillow. Usage : python3 scripts/site/extraire_recettes.py /chemin/vers/Meal-App
"""
from pathlib import Path
import datetime
import json
import sys

from PIL import Image

ICI = Path(__file__).parent
IMAGES = ICI.parent.parent / 'images' / 'plats'
CHAMPS = ['recipe_key', 'content_version', 'title_fr', 'description_fr', 'difficulty', 'servings', 'times', 'tags', 'ingredient_groups',
          'ingredients', 'steps', 'storage', 'batch_cooking', 'cuisine_code', 'category_code', 'suitable_meal_slots']
# recipe_key du catalogue → adresse sur le site (/recettes/<adresse>/), dans l'ordre d'affichage. Une adresse publiée ne change plus.
CHOIX = {
    'spaghetti-carbonara-004': 'spaghetti-carbonara',
    'poulet-a-la-moutarde-001': 'poulet-a-la-moutarde',
    'quiche-aux-poireaux-027': 'quiche-aux-poireaux',
    'veloute-de-courge-aux-pommes-046': 'veloute-de-courge-aux-pommes',
    'coreenne-bibimbap-au-buf-001': 'bibimbap-au-boeuf',
    'galettes-completes-au-jambon-046': 'galette-complete',
    'saumon-fondant-aux-poireaux-021': 'saumon-aux-poireaux',
    'lasagnes-a-la-bolognaise-012': 'lasagnes-bolognaise',
    'indienne-dal-tadka-001': 'dal-de-lentilles',
    'poulet-roti-au-citron-et-au-thym-007': 'poulet-roti-citron-thym',
    'risotto-aux-champignons-017': 'risotto-aux-champignons',
    'gratin-d-endives-au-jambon-050': 'gratin-endives-jambon',
    'conchiglie-aux-courgettes-et-ricotta-014': 'pates-courgettes-ricotta',
    'poulet-basquaise-express-003': 'poulet-basquaise',
    'tartiflette-de-semaine-030': 'tartiflette',
    'salade-grecque-traditionnelle-045': 'salade-grecque',
    'boulettes-de-buf-a-la-tomate-016': 'boulettes-de-boeuf-sauce-tomate',
    'ratatouille-a-la-cocotte-032': 'ratatouille',
    'cabillaud-a-la-tomate-et-aux-olives-019': 'cabillaud-tomate-olives',
    'gratin-dauphinois-rapide-029': 'gratin-dauphinois',
    'blanquette-de-poulet-express-006': 'blanquette-de-poulet',
    'croque-monsieur-a-l-emmental-045': 'croque-monsieur',
    'moussaka-grecque-express-001': 'moussaka',
    'marocaine-chakchouka-familiale-aux-tomates-et-poivrons-025': 'chakchouka',
    'buf-bourguignon-express-013': 'boeuf-bourguignon',
    'omelette-aux-champignons-et-ciboulette-024': 'omelette-aux-champignons',
    'paella-valencienne-au-poulet-et-au-lapin-001': 'paella-valencienne',
    'papillotes-de-cabillaud-aux-poireaux-020': 'papillote-de-cabillaud',
    'lentilles-mijotees-aux-carottes-036': 'lentilles-aux-carottes',
    'gnocchi-maison-sauce-tomate-041': 'gnocchi-sauce-tomate',
    'courgettes-gratinees-a-la-mozzarella-037': 'courgettes-gratinees-mozzarella',
    'facile-francaise-soupe-de-lentilles-vertes-au-potiron-055': 'soupe-de-lentilles-au-potiron',
    'saumon-roti-a-la-moutarde-022': 'saumon-roti-a-la-moutarde',
    'paella-aux-fruits-de-mer-002': 'paella-aux-fruits-de-mer',
    'risotto-a-la-courge-019': 'risotto-a-la-courge',
}

# Quand la description du catalogue ne dit rien du plat, une phrase écrite pour le site, tirée des ingrédients et des étapes.
CHAPOS = {
    'veloute-de-courge-aux-pommes': 'La courge et la pomme de terre mijotent avec deux pommes, puis tout est mixé avec une pincée de muscade.',
    'dal-de-lentilles': 'Des lentilles corail fondantes, cuites avec de la tomate, du gingembre, du cumin et du curcuma. À servir avec du riz.',
    'salade-grecque': 'Tomates, concombres, olives noires et feta en gros morceaux : quinze minutes et aucune cuisson.',
    'paella-valencienne': 'Le riz cuit sans être remué, avec du poulet, du lapin, des haricots verts et du paprika.',
    'paella-aux-fruits-de-mer': 'Crevettes, moules et calamars sur un riz rond cuit au bouillon et à la tomate.',
    'chakchouka': 'Des œufs cuits doucement dans une sauce épaisse de tomates et de poivrons, relevée de cumin et de paprika.',
    'soupe-de-lentilles-au-potiron': 'Lentilles vertes et potiron cuisent ensemble dans le même faitout, avec un peu de thym.',
    'gratin-pates-haricots-mozzarella': 'Des pâtes, des haricots blancs et des tomates à l’origan, gratinés sous la mozzarella.',
    'semoule-pois-chiches-courgettes': 'Des courgettes poêlées au cumin et des pois chiches, mélangés à la semoule avec le jus d’un citron.',
    'legumes-racines-rotis': 'Carottes, panais, navets et betteraves rôtis au beurre et au thym, jusqu’à ce qu’ils soient tendres.',
}
# Calories par portion et « végétarien », calculés par l'application (base du 26 décembre 2026).
CALCULS = {
    'bibimbap-au-boeuf': (562, False),
    'blanquette-de-poulet': (600, False),
    'boeuf-bourguignon': (738, False),
    'boulettes-de-boeuf-sauce-tomate': (701, False),
    'cabillaud-tomate-olives': (486, False),
    'chakchouka': (315, True),
    'courgettes-gratinees-mozzarella': (327, True),
    'croque-monsieur': (500, False),
    'dal-de-lentilles': (357, True),
    'galette-complete': (664, False),
    'gnocchi-sauce-tomate': (454, True),
    'gratin-dauphinois': (442, True),
    'gratin-endives-jambon': (454, False),
    'gratin-pates-haricots-mozzarella': (600, True),
    'hachis-parmentier': (561, False),
    'lasagnes-bolognaise': (841, False),
    'legumes-racines-rotis': (200, True),
    'lentilles-aux-carottes': (451, False),
    'moussaka': (693, False),
    'omelette-aux-champignons': (225, True),
    'omelette-pommes-terre': (322, True),
    'paella-aux-fruits-de-mer': (549, False),
    'paella-valencienne': (681, False),
    'papillote-de-cabillaud': (274, False),
    'pates-courgettes-ricotta': (538, True),
    'pates-tomates-roquette': (594, True),
    'poulet-a-la-moutarde': (585, False),
    'poulet-basquaise': (514, False),
    'poulet-roti-citron-thym': (376, False),
    'quiche-aux-poireaux': (633, True),
    'ratatouille': (408, True),
    'risotto-a-la-courge': (470, False),
    'risotto-aux-champignons': (473, False),
    'salade-grecque': (327, True),
    'saumon-aux-poireaux': (710, False),
    'saumon-roti-a-la-moutarde': (485, False),
    'semoule-pois-chiches-courgettes': (516, True),
    'soupe-de-lentilles-au-potiron': (337, True),
    'spaghetti-carbonara': (623, False),
    'tartiflette': (719, False),
    'veloute-carottes-thym': (189, False),
    'veloute-de-courge-aux-pommes': (197, False),
}


def main(depot: Path) -> None:
    cible = ICI / 'recettes-catalogue.json'
    donnees = json.loads(cible.read_text(encoding='utf-8'))
    # Les recettes déjà sur le site et absentes de CHOIX (les sept du guide) ne bougent pas.
    gardees = [r for r in donnees['recettes'] if r['image'] not in CHOIX.values()]
    trouvees = {}
    for f in sorted((depot / 'data/recipes/generated').glob('*.json')):
        for r in json.loads(f.read_text(encoding='utf-8'))['recipes']:
            if r['recipe_key'] in CHOIX and r.get('content_version', 1) >= trouvees.get(r['recipe_key'], {}).get('content_version', 0):
                trouvees[r['recipe_key']] = {**{k: r.get(k) for k in CHAMPS}, 'image': CHOIX[r['recipe_key']], 'source': f.name}
    manque = set(CHOIX) - set(trouvees)
    if manque:
        raise SystemExit(f'absentes du catalogue : {sorted(manque)}')
    dates = {r['image']: r['publie'] for r in donnees['recettes']}  # la première mise en ligne d'une fiche ne change plus
    donnees['recettes'] = gardees + [trouvees[k] for k in CHOIX]
    for r in donnees['recettes']:
        r['publie'] = dates.get(r['image'], datetime.date.today().isoformat())
        r['chapo'] = CHAPOS.get(r['image'], r['description_fr'])
        r['kcal'], r['vegetarien'] = CALCULS[r['image']]
    donnees['extrait_le'] = datetime.date.today().isoformat()
    cible.write_text(json.dumps(donnees, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    for cle, adresse in CHOIX.items():
        image = Image.open(depot / 'data/recipes/images' / f'{cle}.webp').convert('RGB')
        for largeur in (320, 640, 1200):
            image.resize((largeur, round(largeur * image.height / image.width)), Image.LANCZOS).save(IMAGES / f'{adresse}-{largeur}.webp', quality=78, method=6)
    print(f"{len(donnees['recettes'])} recettes")


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
