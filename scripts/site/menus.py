"""Les semaines déjà composées (/generateur-de-menus/<slug>/) : les plats, les textes et la liste de courses.

Les plats sont des fiches du site ; leurs prix viennent de prix-recettes.json (extraire_prix.py). Les totaux et la liste
de courses sont calculés ici : aucun montant n'est écrit à la main. Une adresse publiée ne change plus.
Dans les textes, {total}, {part}, {bas} et {haut} prennent la valeur calculée de la semaine.
"""
from __future__ import annotations

import json
from pathlib import Path

ICI = Path(__file__).parent
PRIX = json.loads((ICI / 'prix-recettes.json').read_text(encoding='utf-8'))
RECETTES = {r['image']: r for r in json.loads((ICI / 'recettes-catalogue.json').read_text(encoding='utf-8'))['recettes']}
JOURS = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche']
PUBLIES = '2026-12-26'
PERSONNES = 4

# Ingrédient du catalogue → (nom au singulier, au pluriel, rayon). Le contrôle échoue si un plat en demande un autre.
RAYONS = ['Fruits et légumes', 'Boucherie et charcuterie', 'Poissonnerie', 'Crèmerie, fromages et œufs', 'Boulangerie', 'Épicerie', 'Déjà dans le placard ?']
FL, BO, PO, CR, PA, EP, PL = RAYONS
COURSES = {
    'en:potato': ('Pommes de terre', None, FL), 'en:onion': ('Oignon', 'Oignons', FL), 'en:garlic': ('Ail', None, FL), 'en:carrot': ('Carotte', 'Carottes', FL),
    'en:leek': ('Poireau', 'Poireaux', FL), 'en:courgette': ('Courgette', 'Courgettes', FL), 'en:lemon': ('Citron', 'Citrons', FL), 'en:mushroom': ('Champignons', None, FL),
    'en:rocket': ('Roquette', None, FL), 'en:lettuce': ('Laitue', 'Laitues', FL), 'en:pumpkin': ('Courge', None, FL), 'en:parsley': ('Persil', None, FL),
    'en:basil': ('Basilic', None, FL), 'en:chives': ('Ciboulette', None, FL), 'en:thyme': ('Thym', None, FL),
    'en:beef': ('Bœuf haché', None, BO), 'en:chicken-breast': ('Blanc de poulet', None, BO), 'en:cooked-ham': ('Jambon cuit', None, BO), 'en:lardon': ('Lardons', None, BO),
    'en:salmon': ('Saumon', None, PO), 'en:cod': ('Cabillaud', None, PO), 'en:shrimp': ('Crevettes', None, PO), 'en:mussel': ('Moules', None, PO), 'en:squid': ('Calamars', None, PO),
    'en:egg': ('Œuf', 'Œufs', CR), 'en:milk': ('Lait', None, CR), 'en:cream': ('Crème entière', None, CR), 'en:butter': ('Beurre', None, CR), 'en:emmental': ('Emmental', None, CR),
    'en:parmigiano-reggiano': ('Parmesan', None, CR), 'en:mozzarella': ('Mozzarella', None, CR), 'en:ricotta': ('Ricotta', None, CR), 'en:reblochon': ('Reblochon', None, CR),
    'en:bread': ('Pain', None, PA),
    'en:pasta': ('Pâtes', None, EP), 'en:long-grain-rice': ('Riz long grain', None, EP), 'en:arborio-rice': ('Riz arborio', None, EP), 'en:round-rice': ('Riz rond', None, EP),
    'en:green-lentils': ('Lentilles vertes', None, EP), 'en:crushed-tomato': ('Tomates écrasées', None, EP), 'en:dried-tomatoes': ('Tomates séchées', None, EP),
    'en:black-olive': ('Olives noires', None, EP), 'en:broth': ('Bouillon', None, EP), 'en:flour': ('Farine', None, EP), 'en:buckwheat-flour': ('Farine de sarrasin', None, EP),
    'en:mustard': ('Moutarde', None, EP), 'en:white-wine': ('Vin blanc sec', None, EP),
    'en:olive-oil': ('Huile d’olive', None, PL), 'en:wine-vinegar': ('Vinaigre de vin', None, PL), 'en:nutmeg': ('Muscade', None, PL),
    'en:salt': ('Sel', None, PL), 'en:black-pepper': ('Poivre', None, PL),
}
UNITES = {'piece': ('', ''), 'clove': ('gousse', 'gousses'), 'sprig': ('brin', 'brins'), 'slice': ('tranche', 'tranches'), 'fillet': ('filet', 'filets'),
          'pinch': ('pincée', 'pincées'), 'head': ('', ''), 'bunch': ('botte', 'bottes')}

MENUS = [
    {'slug': 'pas-cher', 'carte': 'Une semaine pas chère', 'lien': 'notre menu de la semaine pas cher', 'photo': 5, 'reglages': 'personnes=4&budget=50',
     'titre': 'Menu de la semaine pas cher : 7 dîners pour 4, environ {total} €',
     'description': 'Sept dîners pour quatre personnes à environ {total} €, soit {part} € par portion : les recettes, la liste de courses et le prix estimé de chaque plat.',
     'h1': 'Un menu de la semaine pas cher : 7 dîners, environ {total} €',
     'chapo': 'Pour quatre personnes, cette semaine revient à environ {part} € par portion. Des lentilles, des œufs, des pâtes et des pommes de terre, sans manger deux fois la même chose.',
     'plats': ['lentilles-aux-carottes', 'omelette-pommes-terre', 'pates-courgettes-ricotta', 'gratin-dauphinois', 'croque-monsieur', 'quiche-aux-poireaux', 'gnocchi-sauce-tomate'],
     'conseils_titre': 'Pourquoi cette semaine revient moins cher',
     'conseils': [
         ('Peu de viande, pas de poisson.', 'Le jambon des croque-monsieur est la seule viande de la semaine. Les lentilles, les œufs et le fromage prennent sa place.'),
         ('Les mêmes produits servent plusieurs fois.', 'Les pommes de terre vont dans l’omelette, le gratin et les gnocchi. Les poireaux vont dans les lentilles et la quiche. On finit ce qu’on achète.'),
         ('Du temps le week-end, à la place des plats tout prêts.', 'La pâte de la quiche et les gnocchi se font à la maison. Comptez environ une heure et demie pour chacun, le samedi et le dimanche.')],
     'echanges_titre': 'Pour changer un soir',
     'echanges_texte': 'Ces plats coûtent tous moins de 9 € pour quatre. Les deux veloutés sont plus légers : prévoyez du pain et un morceau de fromage.',
     'echanges': ['veloute-carottes-thym', 'veloute-de-courge-aux-pommes', 'risotto-a-la-courge', 'courgettes-gratinees-mozzarella'],
     'questions': [
         ('Quel budget prévoir pour les dîners d’une semaine à quatre ?', 'Avec ce menu, environ {total} € pour sept dîners et quatre personnes, soit environ {part} € par portion. Les petits-déjeuners, les déjeuners et les desserts ne sont pas compris.'),
         ('Pourquoi mon ticket de caisse sera-t-il plus élevé ?', 'Nous comptons la quantité utilisée dans les recettes, pas le paquet entier. Si vous achetez un kilo de farine, le reste servira plus tard, mais vous le payez cette semaine. Les prix changent aussi d’un magasin à l’autre.'),
         ('Ce menu convient-il à une autre taille de famille ?', 'Oui. Les quantités sont pour quatre : divisez-les par deux à deux, ou ajoutez la moitié à six. Le générateur de menus fait ce calcul pour vous, de une à dix personnes.')]},
    {'slug': 'famille-4-personnes', 'carte': 'Une semaine en famille', 'lien': 'notre menu de la semaine pour une famille de 4', 'photo': 3, 'reglages': 'personnes=4',
     'titre': 'Menu de la semaine pour une famille de 4 : dîners et courses',
     'description': 'Un menu de la semaine pour 4 personnes : 45 minutes au plus en semaine, viande, poisson et plats végétariens, avec les recettes et la liste de courses.',
     'h1': 'Un menu de la semaine pour une famille de 4 personnes',
     'chapo': 'Sept dîners familiaux et variés. Du lundi au vendredi, aucun ne prend plus de 45 minutes. Le week-end, comptez environ une heure. La semaine revient à environ {total} €.',
     'plats': ['poulet-a-la-moutarde', 'pates-tomates-roquette', 'omelette-aux-champignons', 'boulettes-de-boeuf-sauce-tomate', 'saumon-roti-a-la-moutarde', 'galette-complete', 'hachis-parmentier'],
     'conseils_titre': 'Pour que tout le monde mange la même chose',
     'conseils': [
         ('Gardez une part simple.', 'Mettez de côté un peu de pâtes avant d’ajouter les tomates séchées et la roquette. Pour l’omelette, faites-en deux : une aux champignons, une nature.'),
         ('Avancez la veille.', 'Le hachis se monte la veille et passe au four au dernier moment. La pâte à galettes se garde 24 heures au réfrigérateur.'),
         ('Pensez aux plus petits.', 'Sur la galette complète, le jaune d’œuf reste coulant. Pour un jeune enfant ou une femme enceinte, cuisez l’œuf plus longtemps.')],
     'echanges_titre': 'Pour faire baisser le total',
     'echanges_texte': 'Le saumon et les boulettes sont les deux plats les plus chers de la semaine. En les remplaçant par la quiche et les gnocchi, vous économisez environ {economie} €. Gardez alors ces deux plats pour le week-end : ils prennent environ une heure et demie.',
     'economie': (['saumon-roti-a-la-moutarde', 'boulettes-de-boeuf-sauce-tomate'], ['quiche-aux-poireaux', 'gnocchi-sauce-tomate']),
     'echanges': ['quiche-aux-poireaux', 'gnocchi-sauce-tomate', 'croque-monsieur', 'spaghetti-carbonara'],
     'questions': [
         ('Combien coûtent sept dîners pour une famille de quatre ?', 'Ce menu revient à environ {total} €, soit environ {part} € par portion. C’est une estimation : elle compte la quantité utilisée de chaque ingrédient, au prix courant en France.'),
         ('Faut-il cuisiner chaque soir ?', 'Pas forcément. Les boulettes et le hachis se congèlent : vous pouvez les préparer un jour où vous avez du temps. Le saumon et l’omelette, eux, se mangent le jour même.'),
         ('Quand acheter le poisson ?', 'Le jour du repas ou la veille. Dans ce menu, le saumon est prévu le vendredi : achetez-le le jeudi ou le vendredi, à part du reste des courses.'),
         ('Et si quelqu’un a une allergie ?', 'Ce menu contient du gluten, du lait, des œufs, du poisson et de la moutarde. Avec une allergie à table, composez plutôt la semaine avec le générateur : il écarte les plats qui contiennent l’allergène coché.')]},
    {'slug': 'sans-gluten', 'carte': 'Une semaine sans gluten', 'lien': 'notre menu de la semaine sans gluten', 'photo': 1, 'reglages': 'personnes=4&regime=gluten_free', 'sans_gluten': True,
     'titre': 'Menu de la semaine sans gluten : 7 dîners et liste de courses',
     'description': 'Sept dîners sans gluten pour quatre, avec du riz, des pommes de terre, du poisson et des légumes. Les recettes, la liste de courses et les étiquettes à lire.',
     'h1': 'Un menu de la semaine sans gluten',
     'chapo': 'Sept dîners sans blé, sans seigle et sans orge. Ils se cuisinent avec du riz, des pommes de terre, des œufs, du poisson et des légumes, sans pâtes ni farine spéciales.',
     'plats': ['omelette-pommes-terre', 'cabillaud-tomate-olives', 'risotto-a-la-courge', 'poulet-roti-citron-thym', 'courgettes-gratinees-mozzarella', 'tartiflette', 'paella-aux-fruits-de-mer'],
     'verifier': [
         ('Le bouillon.', 'Il sert dans le risotto et la paella. Beaucoup de cubes contiennent plusieurs ingrédients : choisissez-en un qui porte la mention « sans gluten ».'),
         ('Les lardons.', 'Ils vont dans la tartiflette. L’Assurance Maladie rappelle que le gluten se cache très souvent dans la charcuterie.'),
         ('Le poivre et les épices moulus.', 'Ils font partie des produits à vérifier. Du poivre en grains, moulu à la maison, évite la question.'),
         ('La cuisine.', 'Quelques miettes suffisent à salir un plat. Prenez une planche, une passoire et des ustensiles bien propres, loin du pain et de la farine.')],
     'conseils_titre': 'Comment la semaine est construite',
     'conseils': [
         ('Des plats qui n’ont jamais eu de gluten.', 'Le riz et les pommes de terre remplacent les pâtes et le pain. Rien ici n’est une copie sans gluten d’un plat au blé.'),
         ('Du poisson au bon moment.', 'Le cabillaud est prévu le mardi et la paella le dimanche. Achetez poisson et fruits de mer le jour même ou la veille.'),
         ('Une tartiflette prête d’avance.', 'Elle se monte la veille, sans le fromage. Il se pose juste avant de passer au four.')],
     'echanges_titre': 'Pour changer un soir',
     'echanges_texte': 'Ces plats n’ont pas non plus d’ingrédient avec du gluten. Pour la moutarde, lisez aussi l’étiquette.',
     'echanges': ['poulet-a-la-moutarde', 'saumon-roti-a-la-moutarde', 'gratin-dauphinois', 'salade-grecque'],
     'questions': [
         ('Quelles céréales contiennent du gluten ?', 'Le blé, dont l’épeautre et le kamut, l’orge, le seigle et leurs croisements, comme le triticale. C’est la liste de l’Assurance Maladie. On les retrouve dans le pain, les pâtes, la semoule et beaucoup de sauces liées à la farine.'),
         ('Par quoi remplacer les pâtes et le pain ?', 'Par du riz, du maïs, du sarrasin ou des pommes de terre. Pour l’avoine, l’Assurance Maladie conseille de ne prendre que des produits destinés aux personnes atteintes de maladie cœliaque.'),
         ('Que veut dire « sans gluten » sur une étiquette ?', 'Que le produit contient au maximum 20 mg de gluten par kilo. La mention « très faible teneur en gluten » va jusqu’à 100 mg par kilo et ces produits sont déconseillés en cas de maladie cœliaque.'),
         ('Ce menu convient-il à une personne cœliaque ?', 'Aucun ingrédient des recettes n’est une céréale à gluten, mais les produits du commerce peuvent en contenir des traces. Lisez chaque étiquette et suivez les conseils de votre médecin ou de votre diététicien.')],
     'sources': [('Régime alimentaire sans gluten en cas de maladie cœliaque, Assurance Maladie, 3 août 2026', 'https://www.ameli.fr/assure/sante/themes/intolerance-gluten-maladie-coeliaque/regime-alimentaire'),
                 ('Enquête sur les produits sans gluten, DGCCRF, 28 juillet 2020', 'https://www.economie.gouv.fr/dgccrf/laction-de-la-dgccrf/les-enquetes-et-les-controles/enquete-sur-les-produits-sans-gluten')]},
]


def euros(x: float) -> str:
    return f'{x:.2f}'.replace('.', ',')


def prix(image: str) -> float:
    return PRIX['recettes'][image]['milieu']


def total(menu: dict, champ: str = 'milieu') -> float:
    return round(sum(PRIX['recettes'][x][champ] for x in menu['plats']), 2)


def texte(menu: dict, modele: str) -> str:
    valeurs = {'total': round(total(menu)), 'part': euros(total(menu) / (len(menu['plats']) * PERSONNES)),
               'bas': round(total(menu, 'bas')), 'haut': round(total(menu, 'haut'))}
    if 'economie' in menu:
        avant, apres = menu['economie']
        valeurs['economie'] = round(sum(map(prix, avant)) - sum(map(prix, apres)))
    return modele.format(**valeurs)


def quantite(valeur: float, unite: str) -> str:
    if unite in {'g', 'ml'}:
        grand = {'g': 'kg', 'ml': 'litre'}[unite]
        if valeur >= 1000:
            v = f'{valeur / 1000:.2f}'.rstrip('0').rstrip('.').replace('.', ',')
            return f'{v} {grand}{"s" if grand == "litre" and valeur >= 2000 else ""}'
        return f'{valeur:g} {unite}'
    sing, plur = UNITES[unite]
    v = '½' if valeur == .5 else f'{valeur:g}'.replace('.', ',')
    return f'{v} {plur if valeur > 1 else sing}'.strip()


def courses(menu: dict) -> list[tuple[str, list[tuple[str, str]]]]:
    """La liste de courses de la semaine, par rayon : les quantités des recettes, additionnées."""
    sommes: dict[str, dict[str, float]] = {}
    for image in menu['plats']:
        for i in RECETTES[image]['ingredients']:
            if i['off_id'] == 'en:water':
                continue
            s = sommes.setdefault(i['off_id'], {})
            if i['quantity'] is not None:
                s[i['unit_code']] = s.get(i['unit_code'], 0) + float(i['quantity'])
    rayons: dict[str, list[tuple[str, str]]] = {r: [] for r in RAYONS}
    for cle, s in sommes.items():
        sing, plur, rayon = COURSES[cle]
        combien = ' et '.join(quantite(v, u) for u, v in s.items())
        rayons[rayon].append((plur if plur and sum(s.values()) > 1 else sing, combien))
    return [(r, sorted(l, key=lambda x: x[0].replace('Œ', 'Oe').replace('É', 'E'))) for r, l in rayons.items() if l]


# Ce que les pages affirment, vérifié à chaque construction.
for _m in MENUS:
    assert len(_m['plats']) == len(set(_m['plats'])) == 7, _m['slug']
    assert all(RECETTES[x]['servings'] == PERSONNES and x in PRIX['recettes'] for x in _m['plats'] + _m['echanges']), _m['slug']
    assert not set(_m['plats']) & set(_m['echanges']), _m['slug']
    if _m.get('sans_gluten'):
        assert all(PRIX['recettes'][x]['sans_gluten'] for x in _m['plats'] + _m['echanges']), 'un plat contient du gluten'
_famille = next(m for m in MENUS if m['slug'] == 'famille-4-personnes')
assert all(RECETTES[x]['times']['total_minutes'] <= 45 for x in _famille['plats'][:5]), 'un soir de semaine dépasse 45 minutes'
assert sorted(_famille['plats'], key=prix)[-2:] == ['boulettes-de-boeuf-sauce-tomate', 'saumon-roti-a-la-moutarde'], 'plats les plus chers'
