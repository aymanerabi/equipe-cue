from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand

from store.models import Product, ProductImage

HOME = Path(settings.BASE_DIR) / "static" / "img" / "home"

# nom de l'article -> photo (la photo devient l'image principale ; l'ancienne passe dans la galerie)
PHOTOS = {
    "Table de snooker 12 pieds (3,82 m) ardoise": "table-snooker.jpg",
    "Table de snooker 10 pieds (familiale)": "table-snooker.jpg",
    "Table de pool anglais 7 pieds (Blackball)": "table-pool-anglais.jpg",
    "Table de pool anglais 6 pieds": "table-pool-anglais.jpg",
    "Craie Taom bonne qualité": "craie-taom.jpg",
}


class Command(BaseCommand):
    help = "Met les photos de la vitrine sur les articles correspondants."

    def handle(self, *args, **o):
        n = 0
        for name, fn in PHOTOS.items():
            p = Product.objects.filter(name=name).first()
            if p and not p.is_featured:
                p.is_featured = True  # mis en avant sur l'accueil
                p.save(update_fields=["is_featured"])
            if not p or (p.image and Path(p.image.name).stem.startswith(Path(fn).stem)):
                continue
            if p.image:  # garder l'ancienne photo dans la galerie
                ProductImage.objects.create(product=p, image=p.image.name, position=0)
            with (HOME / fn).open("rb") as fh:
                p.image.save(fn, File(fh), save=True)
            n += 1
        self.stdout.write(self.style.SUCCESS(f"{n} articles mis à jour avec les nouvelles photos."))
