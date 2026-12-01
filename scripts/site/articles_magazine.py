"""Articles du magazine, rédigés le 29 novembre 2026 (session principale).

Chaque affirmation vérifiable porte un appel [n] vers une source lue le jour même :
Santé.fr (informations de l'Anses et de Santé publique France), l'outil Impact CO2 de
l'ADEME et les fiches du catalogue de l'application. Les conseils de cuisine sans appel
sont des conseils pratiques, pas des faits. Les images sont générées par IA (ChatGPT,
outil image_gen) et le disent.

Format : listes de blocs (type, contenu). Les appels [1] ou [1,2] deviennent des renvois.
"""

CONSULTE = '29 novembre 2026'

PROTEINES = {
    'slug': 'proteines-du-diner', 'rubrique': 'nutrition', 'type': 'Repères',
    'titre': 'Les protéines du dîner : de quoi la famille a-t-elle besoin ?',
    'chapo': 'Faut-il de la viande ou du poisson tous les soirs ? Les repères officiels proposent plutôt d’alterner sur la semaine les sources animales et végétales.',
    'image': 'proteines', 'alt': 'Un bol de lentilles aux carottes, des œufs mollets, un pavé de saumon et des pois chiches rôtis sur un linge crème',
    'legende': 'Lentilles, œufs, saumon, pois chiches : quatre sources de protéines, animales et végétales.',
    'essentiel': [
        'Pour un adulte en bonne santé, la référence nutritionnelle est de 0,83 g de protéines par kilo de poids et par jour.[1]',
        'Viande, volaille, poisson, œufs et légumes secs peuvent alterner sur la semaine.[2]',
        'Les repères de la semaine : des légumes secs au moins deux fois, du poisson deux fois dont un gras, et 500 g de viande hors volaille au maximum.[2,3,4]',
    ],
    'sections': [
        ('role', 'À quoi servent les protéines ?', [
            ('p', 'Notre organisme fabrique ses protéines à partir des acides aminés. Elles servent à renouveler les muscles, la peau, les cheveux, les ongles et le tissu osseux. Elles entrent aussi dans la fabrication des enzymes, de l’hémoglobine, de certaines hormones et des anticorps.[1]'),
        ]),
        ('combien', 'Combien en faut-il ?', [
            ('p', 'En 2007, l’Anses a fixé la référence nutritionnelle en protéines des adultes en bonne santé à 0,83 g par kilo de poids corporel et par jour. En 2016, elle a précisé que les protéines devaient représenter de 10 à 20 % de l’apport énergétique total des adultes.[1]'),
            ('p', 'Un calcul simple : pour un adulte en bonne santé de 70 kg, 70 × 0,83 donne environ 58 g de protéines par jour, sur l’ensemble des repas et pas seulement au dîner.'),
            ('p', 'Pour les enfants, les femmes enceintes ou allaitantes, les personnes âgées et les personnes physiquement très actives, l’Anses a défini d’autres intervalles de référence.[1] À table, Santé publique France donne un repère simple : entre 4 et 6 ans, un œuf ou une portion de 50 g de volaille, de viande ou de poisson suffit ; vers 11 ans, la portion rejoint celle d’un adulte, environ 100 g.[2,4]'),
            ('encadre', 'Et si l’on en mange trop ?', 'Faute de données suffisantes, aucune limite supérieure de sécurité n’a pu être fixée pour l’apport en protéines.[1] Ce n’est pas une raison pour en manger davantage : les repères de la semaine, plus bas, restent la meilleure boussole.'),
        ]),
        ('origine', 'Animales ou végétales ?', [
            ('p', 'Les protéines animales viennent de la viande, du poisson, des œufs, du lait et des produits laitiers. Les protéines végétales viennent surtout des graines oléagineuses, des légumes secs et des céréales.[1]'),
            ('p', 'Les protéines animales sont en général plus riches en acides aminés indispensables ; certaines protéines végétales peuvent avoir une teneur limitante en certains de ces acides aminés.[1]'),
            ('p', 'Faut-il pour autant associer céréales et légumineuses à chaque repas ? L’Anses estime que non : nos sources de protéines sont assez variées pour ne pas craindre un manque qui justifierait de les combiner systématiquement.[1] Pour remplacer la viande, Santé publique France conseille d’associer les légumes secs à un féculent : pois chiches et semoule, lentilles et riz, haricots rouges et maïs.[3]'),
        ]),
        ('semaine', 'Les repères de la semaine', [
            ('p', 'Santé publique France propose d’alterner sur la semaine, pour toute la famille, la viande, la volaille, le poisson, les œufs et les légumes secs.[2] Ses repères :'),
            ('ul', [
                '<b>Légumes secs</b> (lentilles, haricots, pois chiches) : au moins deux fois par semaine.[3]',
                '<b>Poisson</b> : deux fois par semaine, dont un poisson gras comme la sardine, le maquereau, le hareng ou le saumon. Une portion fait environ 100 g, soit un petit pavé de saumon ou une boîte de sardines.[4]',
                '<b>Viande hors volaille</b> (porc, bœuf, veau, mouton, agneau, abats) : 500 g par semaine au maximum, soit environ trois ou quatre steaks. La volaille est à privilégier.[2]',
                '<b>Dans l’assiette</b>, viande, volaille, poisson ou œufs peuvent entrer dans le plat principal sans en être l’élément dominant, accompagnés de légumes, de féculents ou de légumes secs.[5]',
            ]),
            ('tableau', 'Une idée de semaine de dîners', 'Un exemple d’alternance pour les dîners, à adapter aux quantités, aux autres repas de la semaine et aux goûts du foyer.', ['Soir', 'Au menu', 'Source de protéines'], [
                ['Lundi', 'Lentilles et riz aux carottes', 'Légumes secs'],
                ['Mardi', 'Sardines ou maquereau, pommes de terre', 'Poisson gras'],
                ['Mercredi', 'Omelette aux pommes de terre', 'Œufs'],
                ['Jeudi', 'Poulet rôti et légumes', 'Volaille'],
                ['Vendredi', 'Semoule aux pois chiches', 'Légumes secs'],
                ['Samedi', 'Un autre poisson, en papillote', 'Poisson'],
                ['Dimanche', 'Hachis parmentier', 'Viande'],
            ]),
            ('p', 'L’équilibre se construit sur la semaine, pas sur un seul repas.[5]'),
        ]),
        ('limites', 'Ce que ces repères ne disent pas', [
            ('p', 'Ce sont des repères pour la population générale en bonne santé. Les besoins changent pendant la grossesse, avec l’âge ou une activité physique intense : l’Anses a défini d’autres intervalles de référence pour ces situations.[1] En cas de régime particulier ou de maladie, l’avis d’un médecin ou d’un diététicien prime.'),
            ('p', 'Pour les adultes végétariens, l’Anses a publié en mars 2025 des repères propres, par exemple 75 g de légumes secs par jour pour les lacto-ovo-végétariens et 120 g pour les végétaliens.[1]'),
        ]),
    ],
    'promo': ('Varier les dîners sans y penser', 'Madeleine prépare les dîners de la semaine selon les goûts de chaque membre du foyer. Un plat ne convient pas ? Remplacez-le, la liste de courses suit.'),
    'questions': [
        ('Faut-il de la viande ou du poisson à chaque dîner ?', 'Non. Santé publique France propose d’alterner sur la semaine la viande, la volaille, le poisson, les œufs et les légumes secs.[2]'),
        ('Les légumes secs peuvent-ils remplacer la viande ?', 'Oui, quand ils sont associés à un féculent, de préférence complet ou semi-complet : lentilles et riz, pois chiches et semoule.[3]'),
        ('Quelle portion pour un enfant de 5 ans ?', 'Entre 4 et 6 ans, un œuf ou une portion de 50 g de volaille, de viande ou de poisson suffit.[2]'),
    ],
    'sources': [
        ('Santé.fr, information proposée par l’Anses, « Les protéines : définition, rôle dans l’organisme, sources alimentaires », publié le 22 décembre 2025', 'https://www.sante.fr/les-proteines-definition-role-dans-lorganisme-sources-alimentaires'),
        ('Santé.fr, information proposée par Santé publique France (Manger Bouger), « Limiter la viande pour préserver sa santé », publié le 14 juin 2024', 'https://www.sante.fr/limiter-la-viande-pour-preserver-sa-sante'),
        ('Santé.fr, information proposée par Santé publique France (Manger Bouger), « Augmenter les légumes secs », publié le 9 février 2023', 'https://www.sante.fr/augmenter-les-legumes-secs'),
        ('Santé.fr, information proposée par Santé publique France (Manger Bouger), « Privilégier le poisson pour une alimentation saine », publié le 14 juin 2024', 'https://www.sante.fr/privilegier-le-poisson-pour-une-alimentation-saine'),
        ('Santé.fr, information proposée par Santé publique France (Manger Bouger), « Bien manger : équilibrer et varier son alimentation », publié le 19 juillet 2022', 'https://www.sante.fr/bien-manger-equilibrer-et-varier-son-alimentation'),
    ],
}

LEGUMES = {
    'slug': 'legumes-de-decembre', 'rubrique': 'saison', 'type': 'Guide de saison',
    'titre': 'Les légumes de décembre, du marché à l’assiette',
    'chapo': 'Poireaux, choux, courges et racines : ce que l’outil de l’ADEME classe de saison en décembre, ce que disent ses chiffres, et des idées pour les cuisiner en famille.',
    'image': 'legumes-decembre', 'alt': 'Une cagette en bois remplie de poireaux, carottes, céleri-rave, choux de Bruxelles, chou frisé, courge et panais',
    'legende': 'Poireaux, carottes, céleri, choux, courge et panais : une partie des légumes du calendrier de décembre.',
    'essentiel': [
        'En décembre, l’outil de saisonnalité de l’ADEME liste une vingtaine de légumes, du poireau au topinambour.[1]',
        'Côté fruits, on y trouve notamment la pomme, la poire, le kiwi, la clémentine et la mandarine.[1]',
        'Le même outil chiffre l’impact carbone de chaque produit : environ 30 fois plus pour la mangue importée par avion que pour l’ail.[1]',
    ],
    'sections': [
        ('liste', 'Les légumes du mois', [
            ('p', 'La liste vient de l’outil « Fruits et légumes de saison » d’Impact CO2, le site de l’ADEME, qui s’appuie sur la base de données Agribalyse.[1] Voici une sélection du calendrier de décembre, regroupée pour la cuisine :'),
            ('ul', [
                '<b>Les racines</b> : carotte, navet, panais, betterave, céleri, salsifis et topinambour.[1]',
                '<b>Les choux</b> : chou, chou de Bruxelles et chou-fleur.[1]',
                '<b>Les courges</b> : courge et potiron.[1]',
                '<b>Les feuilles et les bulbes</b> : épinard, mâche, cresson, poireau, oignon, échalote et ail.[1]',
            ]),
        ]),
        ('impact', 'Ce que disent les chiffres de l’outil', [
            ('p', 'Pour chaque fruit ou légume, l’outil de l’ADEME affiche un impact carbone calculé à partir d’Agribalyse. Les écarts entre produits sont grands : environ 0,38 kg équivalent CO2 pour l’ail, 0,4 pour la carotte, 0,61 pour le poireau, et 11,7 pour la mangue importée par avion.[1] Le mode de transport compte : l’outil distingue la mangue importée par bateau de celle importée par avion.[1]'),
            ('encadre', 'De saison ne veut pas dire produit en France', 'Le calendrier de décembre de l’outil comprend aussi la mangue, importée par bateau ou par avion.[1] Pour manger local, regardez l’origine affichée sur l’étal ou l’emballage.'),
            ('p', 'Pour l’assiette, le repère reste le même toute l’année : cinq fruits et légumes par jour.[2]'),
        ]),
        ('famille', 'Les faire aimer à toute la famille', [
            ('p', 'Quelques idées à essayer, selon les goûts de chacun :'),
            ('ul', [
                '<b>Au four</b> : carottes, panais, betteraves et navets coupés en bâtonnets, rôtis avec un filet d’huile, se mangent comme des frites.',
                '<b>En velouté</b> : proposez la courge ou le poireau en soupe lisse à ceux qui trient les morceaux.',
                '<b>En gratin</b> : chou-fleur ou poireaux sous une béchamel.',
                '<b>En salade</b> : mâche, pomme et noix, ou clémentine et carotte râpée, pour un peu de croquant.',
                '<b>Deux fois, deux façons</b> : présentez la carotte autrement, rôtie le lundi, en velouté le jeudi.',
            ]),
            ('recettes', 'Deux recettes de saison du catalogue', ['veloute-carottes-thym', 'legumes-racines-rotis']),
        ]),
    ],
    'promo': ('Le frigo d’abord', 'Madeleine fait entrer dans les menus de la semaine les ingrédients que vous avez déjà, puis prépare une seule liste de courses, rangée par rayon.'),
    'questions': [
        ('Pourquoi la mangue apparaît-elle dans le calendrier de décembre ?', 'L’outil de l’ADEME y range la mangue importée, par bateau ou par avion.[1] Dans ce calendrier, « de saison » ne veut donc pas dire « cultivé en France ».'),
        ('Où trouver la liste des autres mois ?', 'Dans l’outil « Fruits et légumes de saison » d’Impact CO2, qui propose un calendrier mois par mois.[1]'),
        ('Combien de fruits et légumes par jour ?', 'Le repère de Santé publique France est de cinq fruits et légumes par jour.[2]'),
    ],
    'sources': [
        ('ADEME, Impact CO2, « Fruits et légumes de saison », mois de décembre, données Agribalyse 3.2 mises à jour le 15 janvier 2025', 'https://impactco2.fr/outils/fruitsetlegumes'),
        ('Santé.fr, information proposée par Santé publique France (Manger Bouger), « Bien manger : équilibrer et varier son alimentation », publié le 19 juillet 2022', 'https://www.sante.fr/bien-manger-equilibrer-et-varier-son-alimentation'),
    ],
}

BATCH = {
    'slug': 'batch-cooking-hiver', 'rubrique': 'organisation', 'type': 'Guide pratique',
    'titre': 'Batch cooking d’hiver : cinq dîners préparés le dimanche',
    'chapo': 'Une séance de cuisine le dimanche pour des soirs de semaine plus calmes : les plats qui s’y prêtent, l’ordre des préparations et les règles de conservation à respecter.',
    'image': 'batch-cooking', 'alt': 'Des boîtes en verre contenant un velouté orange, des légumes rôtis, des lentilles, une sauce tomate et du riz sur un plan de travail en bois',
    'legende': 'Velouté, légumes rôtis, lentilles, sauce tomate et riz : les bases d’une semaine préparées en une fois.',
    'essentiel': [
        'Un plat cuisiné ne doit pas attendre plus de 2 heures à température ambiante avant d’aller au réfrigérateur.[1,2]',
        'Les restes de repas faits maison se consomment au plus vite, dans les 3 jours ; ces durées sont indicatives.[1]',
        'Pour les derniers soirs de la semaine, on prépare des plats qui se congèlent, dans un congélateur réglé à −18 °C.[1,3]',
    ],
    'sections': [
        ('principe', 'Le principe : deux soirs au réfrigérateur, trois au congélateur', [
            ('p', 'L’idée : cuisiner en une séance les bases de plusieurs repas. La limite tient à la conservation : les restes de repas faits maison se consomment au plus vite, dans les 3 jours, et ces durées sont indicatives.[1]'),
            ('p', 'Pour cinq dîners préparés le dimanche, on garde au réfrigérateur ce qui sera mangé le lundi et le mardi, en respectant le délai propre à chaque recette, et on congèle dès le dimanche ce qui servira du mercredi au vendredi.[1,3]'),
        ]),
        ('plats', 'Des plats qui s’y prêtent', [
            ('p', 'Ces trois fiches du catalogue de Madeleine donnent des indications de conservation et de congélation :[3]'),
            ('ul', [
                '<b>Velouté de carottes au thym</b> : il se congèle très bien, sans perte de texture, et se réchauffe à la casserole en remuant.[3]',
                '<b>Hachis parmentier</b> : il se congèle et se réchauffe 20 minutes au four à 180 °C. Pour le lendemain, il peut aussi se monter la veille et s’enfourner au dernier moment.[3]',
                '<b>Omelette aux pommes de terre</b> : elle se garde 2 jours au réfrigérateur, ne se congèle pas, et se mange très bien froide.[3]',
            ]),
            ('p', 'À côté de ces plats, des bases simples font gagner du temps : des légumes-racines rôtis, des lentilles cuites, une sauce tomate, du riz.'),
        ]),
        ('seance', 'L’ordre de la séance', [
            ('ol', [
                '<b>Le four d’abord.</b> Légumes-racines rôtis et hachis parmentier cuisent pendant que vous préparez le reste.',
                '<b>Puis les casseroles.</b> Velouté, lentilles et sauce tomate mijotent côte à côte.',
                '<b>Pendant les cuissons,</b> lavez et rangez au fur et à mesure.',
                '<b>Refroidissez vite.</b> Répartissez chaque plat en petites quantités peu épaisses, et ne laissez pas un plat chaud plus de 2 heures à température ambiante.[1,2]',
                '<b>Étiquetez</b> chaque boîte avec son contenu et le jour prévu, puis rangez au réfrigérateur ou au congélateur.',
            ]),
            ('tableau', 'Une semaine d’exemple', 'Préparée le dimanche : le réfrigérateur pour les deux premiers soirs, le congélateur pour les suivants.', ['Soir', 'Au menu', 'Rangé'], [
                ['Lundi', 'Omelette aux pommes de terre', 'Réfrigérateur'],
                ['Mardi', 'Légumes-racines rôtis et lentilles', 'Réfrigérateur'],
                ['Mercredi', 'Hachis parmentier', 'Congélateur'],
                ['Jeudi', 'Velouté de carottes au thym', 'Congélateur'],
                ['Vendredi', 'Second hachis parmentier', 'Congélateur'],
            ]),
        ]),
        ('regles', 'Les règles de conservation', [
            ('ul', [
                '<b>Le réfrigérateur</b> : entre 0 et +4 °C au point le plus froid ; un thermomètre permet de le vérifier.[2]',
                '<b>Les plats chauds</b> : évitez de les mettre au réfrigérateur encore chauds, sans dépasser 2 heures d’attente.[2]',
                '<b>Les restes faits maison</b> : au plus vite, dans les 3 jours.[1]',
                '<b>Le congélateur</b> : réglé à −18 °C.[1]',
                '<b>Après décongélation</b> : un produit décongelé ne se recongèle pas.[1]',
            ]),
            ('encadre', 'Pourquoi deux heures ?', 'Certaines préparations cuites peuvent contenir des spores qui, à température ambiante, germent et produisent des toxines. D’où la règle de ne pas dépasser 2 heures avant la réfrigération.[2]'),
        ]),
    ],
    'promo': ('Une seule liste pour la semaine', 'Madeleine additionne les ingrédients de tous les dîners de la semaine et les range par rayon, pour préparer vos courses.'),
    'questions': [
        ('Combien de temps se garde un plat préparé le dimanche ?', 'Les restes de repas faits maison se consomment au plus vite, dans les 3 jours, à titre indicatif.[1] Pour la fin de la semaine, préparez des plats qui se congèlent.'),
        ('Peut-on mettre un plat encore chaud au réfrigérateur ?', 'Mieux vaut l’éviter, sans dépasser 2 heures d’attente.[2] Le répartir en petites quantités peu épaisses le fait refroidir plus vite.[1]'),
        ('Peut-on recongeler un plat décongelé ?', 'Non : un produit congelé ou surgelé ne doit pas être recongelé après une décongélation.[1]'),
    ],
    'sources': [
        ('Santé.fr, information proposée par Santé publique France (Manger Bouger), « Petit guide de la conservation des aliments et règles d’hygiène », publié le 21 avril 2022', 'https://www.sante.fr/petit-guide-de-la-conservation-des-aliments-et-regles-dhygiene'),
        ('Santé.fr, information proposée par l’Anses, « Comment garantir l’hygiène des aliments dans son réfrigérateur ? », publié le 11 décembre 2020', 'https://sante.fr/refrigerateur-et-hygiene-des-aliments'),
        ('Madeleine de Goût, fiches du catalogue de l’application : velouté de carottes au thym, hachis parmentier rapide, omelette aux pommes de terre', None),
    ],
}

ARTICLES_REDIGES = [PROTEINES, LEGUMES, BATCH]

# Articles produits par l'usine éditoriale (~/Developer/usine-editoriale, chaine/article_site.py) : un fichier JSON
# par article, même format que ci-dessus, plus « date » (ISO, date de publication) et « consulte » (ISO).
import json as _json
from pathlib import Path as _Path
for _f in sorted((_Path(__file__).parent / 'articles').glob('*.json')):
    ARTICLES_REDIGES.append(_json.loads(_f.read_text(encoding='utf-8')))
