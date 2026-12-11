from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from store.models import Brand, Category, Product

CATEGORIES = [
    "Tables de billard", "Tapis & draps", "Cannes", "Procédés (tips)", "Gants", "Craies", "Étuis", "Rallonges",
    "Billes", "Supports de craie", "Vêtements", "Accessoires",
]
BRANDS = ["Équipe Pro", "Classic Line", "Royal Snooker", "Thai Master"]

# (nom, catégorie, marque, jeu, prix, ancien prix, mis en avant, description)
DEMO = [
    ("Canne Snooker 3/4 Ébène 145 cm", "Cannes", "Thai Master", "snooker", 4600, None, True,
     "Flèche en frêne, crosse en ébène, procédé 9,5 mm. Livrée avec rallonge."),
    ("Canne Snooker Palissandre One-Piece", "Cannes", "Thai Master", "snooker", 5100, 5600, True,
     "Crosse en palissandre, finition huilée à la main."),
    ("Canne Pool Américain 2 pièces 13 mm", "Cannes", "Équipe Pro", "american", 2800, None, True,
     "Flèche en érable low-deflection, joint radial, procédé 13 mm."),
    ("Queue de casse / saut (Break-Jump)", "Cannes", "Équipe Pro", "american", 1900, None, False,
     "Procédé phénolique dur pour la casse, crosse démontable pour les sauts."),
    ("Canne Pool Anglais 8 mm 57\"", "Cannes", "Classic Line", "british", 1500, 1750, True,
     "Canne 3/4 spéciale blackball, procédé 8 mm."),
    ("Procédé multicouche Soft 9,5 mm", "Procédés (tips)", "Royal Snooker", "snooker", 120, None, False,
     "Cuir de porc 8 couches, dureté souple, très bon effet."),
    ("Procédé multicouche Medium 13 mm", "Procédés (tips)", "Équipe Pro", "american", 150, None, True,
     "Dureté moyenne, idéal pool américain."),
    ("Procédé Hard 8 mm (boîte de 5)", "Procédés (tips)", "Classic Line", "british", 90, None, False,
     "Procédés durs pour cannes de pool anglais."),
    ("Gant 3 doigts noir (main gauche)", "Gants", "Équipe Pro", "all", 140, None, True,
     "Lycra respirant, glisse parfaite sur le pont."),
    ("Gant 3 doigts coloris bleu (main droite)", "Gants", "Classic Line", "all", 140, None, False,
     "Taille unique, coutures renforcées."),
    ("Craie Snooker verte (boîte de 12)", "Craies", "Royal Snooker", "snooker", 110, None, False,
     "Adhérence élevée, peu de dépôts sur le tapis."),
    ("Craie Pool bleue premium", "Craies", "Équipe Pro", "american", 160, 190, True,
     "Craie haute performance, réduit les fausses queues."),
    ("Étui rigide 3/4 aluminium", "Étuis", "Équipe Pro", "snooker", 650, 750, True,
     "Pour canne 3/4 + rallonge, intérieur mousse."),
    ("Étui souple 2x2 cuir", "Étuis", "Classic Line", "american", 900, None, False,
     "Transporte 2 flèches et 2 crosses."),
    ("Rallonge télescopique Mini-Butt", "Rallonges", "Royal Snooker", "snooker", 380, None, False,
     "Se visse sur la crosse, +20 à 35 cm."),
    ("Jeu de billes Snooker 52,4 mm", "Billes", "Royal Snooker", "snooker", 1450, None, False,
     "22 billes en résine phénolique."),
    ("Jeu de billes Pool Américain 57,2 mm", "Billes", "Équipe Pro", "american", 1200, None, False,
     "16 billes numérotées."),
    ("Jeu de billes Blackball 2\"", "Billes", "Classic Line", "british", 950, None, False,
     "7 rouges, 7 jaunes, 1 noire, 1 blanche."),
    ("Support de craie magnétique", "Supports de craie", "Équipe Pro", "all", 230, None, False,
     "S'aimante à la ceinture, garde la craie à portée de main."),
    ("Polo officiel ÉQUIPE CUE", "Vêtements", "Équipe Pro", "all", 450, None, False,
     "Polo de tournoi, tissu technique respirant."),
    ("Triangle Snooker bois", "Accessoires", "Classic Line", "snooker", 260, None, False,
     "Triangle en hêtre pour billes 52,4 mm."),
    ("Serviette de nettoyage de flèche", "Accessoires", "Royal Snooker", "all", 90, None, False,
     "Microfibre, nettoie et lisse la flèche."),
    # --- Tables de billard ---
    ("Table de snooker 12 pieds (3,82 m) ardoise", "Tables de billard", "Royal Snooker", "snooker", 85000, None, True,
     "Table de compétition, ardoise 45 mm en 5 pièces, bandes Northern Rubber, drap 100% laine. "
     "Surface de jeu 3569 x 1778 mm. Livraison et installation incluses."),
    ("Table de snooker 10 pieds (familiale)", "Tables de billard", "Royal Snooker", "snooker", 52000, 58000, False,
     "Version réduite pour salle de jeux, ardoise 30 mm, cadre en chêne."),
    ("Table de pool américain 9 pieds ardoise", "Tables de billard", "Équipe Pro", "american", 46000, None, True,
     "Format tournoi, ardoise 3 pièces 25 mm, poches à paniers, drap bleu tournoi. Surface 2540 x 1270 mm."),
    ("Table de pool américain 8 pieds", "Tables de billard", "Équipe Pro", "american", 34000, None, False,
     "Idéale pour la maison ou le bar, pieds réglables, drap au choix."),
    ("Table de pool anglais 7 pieds (Blackball)", "Tables de billard", "Classic Line", "british", 24000, 27000, True,
     "Table de bar standard, ardoise, monnayeur en option, poches étroites."),
    ("Table de pool anglais 6 pieds", "Tables de billard", "Classic Line", "british", 18500, None, False,
     "Format compact pour petits espaces."),
    ("Drap de billard snooker 6811 (vert)", "Tapis & draps", "Royal Snooker", "snooker", 6500, None, False,
     "Drap laine peigné pour table 12 pieds, pose possible."),
    ("Drap de billard pool 860 (bleu tournoi)", "Tapis & draps", "Équipe Pro", "american", 4200, None, False,
     "Drap rapide pour table 9 pieds."),
    ("Housse de protection pour table", "Tapis & draps", "Classic Line", "all", 650, None, False,
     "Housse en PVC épais, toutes tailles sur demande."),
]


class Command(BaseCommand):
    help = "Crée un compte admin + catégories, marques et articles de démonstration (snooker, pool américain, pool anglais)."

    def add_arguments(self, parser):
        parser.add_argument("--admin-user", default="admin")
        parser.add_argument("--admin-pass", default="admin12345")
        parser.add_argument("--sans-admin", action="store_true",
                            help="Ne crée pas le compte admin de démo (production).")

    def handle(self, *args, **o):
        if not o["sans_admin"] and not User.objects.filter(username=o["admin_user"]).exists():
            User.objects.create_superuser(o["admin_user"], "admin@equipecue.ma", o["admin_pass"])
            self.stdout.write(self.style.SUCCESS(f"Admin créé : {o['admin_user']} / {o['admin_pass']}"))

        cats = {n: Category.objects.get_or_create(name=n)[0] for n in CATEGORIES}
        brands = {n: Brand.objects.get_or_create(name=n)[0] for n in BRANDS}
        for name, c, b, game, price, old, feat, desc in DEMO:
            Product.objects.get_or_create(name=name, defaults=dict(
                category=cats[c], brand=brands[b], game=game, price=price, old_price=old,
                stock=5, is_featured=feat, description=desc,
            ))
        self.stdout.write(self.style.SUCCESS(f"{len(DEMO)} articles de démo prêts."))
