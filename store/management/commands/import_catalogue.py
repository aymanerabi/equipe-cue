import json
from decimal import Decimal
from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand

from store.models import Category, Product

FIX = Path(__file__).resolve().parents[2] / "fixtures"


class Command(BaseCommand):
    help = "Importe le catalogue réel du client (noms, prix, photos). Sans doublons."

    def add_arguments(self, parser):
        parser.add_argument("--masquer-demo", action="store_true",
                            help="Masque (sans supprimer) les articles de démonstration.")

    def handle(self, *args, **o):
        data = json.loads((FIX / "catalogue_client.json").read_text(encoding="utf-8"))
        created = 0
        for it in data:
            cat, _ = Category.objects.get_or_create(name=it["category"])
            p, new = Product.objects.get_or_create(name=it["name"], defaults=dict(
                category=cat, game=it["game"], price=Decimal(it["price"]),
                old_price=Decimal(it["old_price"]) if it["old_price"] else None,
                stock=10, description="Livraison à domicile.",
            ))
            if new:
                created += 1
            if not p.image:
                img = FIX / "catalogue_images" / it["image"]
                if img.exists():
                    with img.open("rb") as fh:
                        p.image.save(it["image"], File(fh), save=True)
        self.stdout.write(self.style.SUCCESS(f"{created} nouveaux articles ({len(data)} dans le catalogue)."))

        if o["masquer_demo"]:
            from store.management.commands.seed_demo import DEMO
            # On garde les tables de billard (vendues par le client)
            n = (Product.objects.filter(name__in=[d[0] for d in DEMO])
                 .exclude(category__name="Tables de billard").update(is_active=False))
            self.stdout.write(f"{n} articles de démo masqués (tables de billard conservées).")
