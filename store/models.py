from django.conf import settings
from django.db import models
from django.utils.text import slugify


def unique_slug(instance, value, max_len=200):
    base = slugify(value)[:max_len] or "item"
    slug, i = base, 2
    Model = instance.__class__
    while Model.objects.filter(slug=slug).exclude(pk=instance.pk).exists():
        slug = f"{base}-{i}"
        i += 1
    return slug


class Category(models.Model):
    name = models.CharField("Nom", max_length=100, unique=True)
    slug = models.SlugField(unique=True, blank=True, editable=False)
    image = models.ImageField("Image", upload_to="categories/", blank=True, null=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Brand(models.Model):
    name = models.CharField("Nom", max_length=100, unique=True)
    logo = models.ImageField("Logo", upload_to="brands/", blank=True, null=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Marque"
        verbose_name_plural = "Marques"

    def __str__(self):
        return self.name


GAME_CHOICES = [
    ("all", "Tous les jeux"),
    ("snooker", "Snooker"),
    ("american", "Pool américain"),
    ("british", "Pool anglais (Blackball)"),
    ("babyfoot", "Babyfoot"),
]


class Product(models.Model):
    name = models.CharField("Nom de l'article", max_length=200)
    game = models.CharField("Type de jeu", max_length=20, choices=GAME_CHOICES, default="all")
    slug = models.SlugField(max_length=220, unique=True, blank=True, editable=False)
    category = models.ForeignKey(Category, verbose_name="Catégorie", on_delete=models.SET_NULL,
                                 null=True, blank=True, related_name="products")
    brand = models.ForeignKey(Brand, verbose_name="Marque", on_delete=models.SET_NULL,
                              null=True, blank=True, related_name="products")
    description = models.TextField("Description", blank=True)
    price = models.DecimalField("Prix (DH)", max_digits=10, decimal_places=2)
    old_price = models.DecimalField("Ancien prix (DH)", max_digits=10, decimal_places=2,
                                    null=True, blank=True, help_text="Optionnel : affiche une promo barrée.")
    stock = models.PositiveIntegerField("Stock", default=1)
    image = models.ImageField("Image principale", upload_to="products/", blank=True, null=True)
    is_active = models.BooleanField("Visible sur le site", default=True)
    is_featured = models.BooleanField("Mettre en avant (accueil)", default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Article"
        verbose_name_plural = "Articles"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.name)
        super().save(*args, **kwargs)

    @property
    def in_stock(self):
        return self.stock > 0

    @property
    def discount_percent(self):
        if self.old_price and self.old_price > self.price:
            return int(round((1 - self.price / self.old_price) * 100))
        return 0

    def __str__(self):
        return self.name


class ProductImage(models.Model):
    """Images supplémentaires (galerie) d'un article."""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField("Image", upload_to="products/gallery/")
    caption = models.CharField("Texte de l'image", max_length=150, blank=True)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]
        verbose_name = "Image d'article"

    def __str__(self):
        return f"Image de {self.product}"


class Order(models.Model):
    STATUS_CHOICES = [
        ("pending", "En attente"),
        ("confirmed", "Confirmée"),
        ("shipped", "Expédiée"),
        ("delivered", "Livrée"),
        ("cancelled", "Annulée"),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders")
    full_name = models.CharField("Nom complet", max_length=150)
    phone = models.CharField("Téléphone", max_length=30)
    city = models.CharField("Ville", max_length=80)
    address = models.TextField("Adresse de livraison")
    note = models.TextField("Note (optionnel)", blank=True)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField("Statut", max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Commande"

    def __str__(self):
        return f"Commande #{self.pk}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
    product_name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    @property
    def subtotal(self):
        return self.price * self.quantity

    def __str__(self):
        return f"{self.quantity} × {self.product_name}"
