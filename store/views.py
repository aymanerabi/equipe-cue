from urllib.parse import quote

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Case, IntegerField, Q, Value, When
from django.http import JsonResponse
from django.urls import reverse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .cart import Cart
from .forms import CheckoutForm, RegisterForm, TrackForm
from .phone import normalize_phone
from .models import GAME_CHOICES, Brand, Category, Order, OrderItem, Product

GAMES = [g for g in GAME_CHOICES if g[0] != "all"]

# Photos de la vitrine "Cannes à la une" (static/img/home/)
CUE_PHOTOS = [
    ("img/home/canne-valise-ouverte.jpg", "Canne 3/4 + valise"),
    ("img/home/canne-vip.jpg", "Canne VIP"),
    ("img/home/canne-grandcues.jpg", "GrandCues fait main"),
    ("img/home/canne-bleue.jpg", "Canne bois bleu"),
    ("img/home/canne-carbone.jpg", "Cannes carbone BenX"),
    ("img/home/canne-valise-noire.jpg", "Set 2 cannes + valise"),
    ("img/home/canne-valise-cuir.jpg", "Canne + valise cuir"),
]


def _active():
    return Product.objects.filter(is_active=True).select_related("category", "brand")


# ---------- Vitrine ----------
def home(request):
    products = _active()
    with_photo = products.exclude(image="")
    featured = list(with_photo.filter(is_featured=True)[:8])
    if len(featured) < 8:  # compléter avec d'autres articles qui ont une photo
        featured += list(with_photo.exclude(pk__in=[p.pk for p in featured])[:8 - len(featured)])
    featured = featured or list(products[:8])
    # Couverture de chaque catégorie : son image, sinon la photo d'un de ses articles
    categories = list(Category.objects.all())
    for c in categories:
        if c.image:
            c.cover = c.image.url
        else:
            p = with_photo.filter(category=c).first()
            c.cover = p.image.url if p else ""
    categories.sort(key=lambda c: not c.cover)
    return render(request, "store/home.html", {
        "featured": featured,
        "categories": categories,
        "brands": Brand.objects.all(),
        "games": GAMES,
        "cue_photos": CUE_PHOTOS,
    })


def product_list(request):
    qs = _active()
    q = request.GET.get("q", "").strip()
    cat = request.GET.get("categorie", "")
    brand = request.GET.get("marque", "")
    sort = request.GET.get("tri", "recent")
    game = request.GET.get("jeu", "")

    if q:
        qs = _rank(qs.filter(_search_q(q)), q)
    if cat:
        qs = qs.filter(category__slug=cat)
    if brand:
        qs = qs.filter(brand_id=brand)
    if game in dict(GAMES):
        qs = qs.filter(Q(game=game) | Q(game="all"))  # les articles "tous jeux" restent visibles
    order = {"prix_asc": "price", "prix_desc": "-price"}.get(sort, "-created_at")
    qs = qs.order_by("rank", order) if q and sort == "recent" else qs.order_by(order)

    page = Paginator(qs, 12).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "store/products.html", {
        "page": page, "q": q, "cat": cat, "brand": brand, "sort": sort, "game": game, "games": GAMES,
        "categories": Category.objects.all(), "brands": Brand.objects.all(),
        "querystring": params.urlencode(),
    })


def _search_q(q):
    """Chaque mot doit apparaître dans le nom, la catégorie, la marque ou la description."""
    cond = Q()
    for word in q.split():
        cond &= (Q(name__icontains=word) | Q(category__name__icontains=word)
                 | Q(brand__name__icontains=word) | Q(description__icontains=word))
    return cond


def _rank(qs, q):
    """Les articles dont le NOM contient la recherche passent en premier."""
    name_match = Q()
    for word in q.split():
        name_match &= Q(name__icontains=word)
    first = q.split()[0]
    return qs.annotate(rank=Case(
        When(Q(name__istartswith=first) & name_match, then=Value(0)),  # commence par le mot
        When(name_match, then=Value(1)),                                # le contient
        default=Value(2), output_field=IntegerField()))


def search_suggest(request):
    q = request.GET.get("q", "").strip()
    if len(q) < 2:
        return JsonResponse({"results": [], "total": 0})
    qs = _rank(_active().filter(_search_q(q)), q).order_by("rank", "name")
    results = [{
        "name": p.name,
        "url": reverse("product_detail", args=[p.slug]),
        "price": f"{p.price:,.2f}".replace(",", " ").replace(".", ",") + " dh",
        "category": p.category.name if p.category else "",
        "image": p.image.url if p.image else "",
    } for p in qs[:6]]
    return JsonResponse({"results": results, "total": qs.count()})


def product_detail(request, slug):
    product = get_object_or_404(_active().prefetch_related("images"), slug=slug)
    related = _active().filter(category=product.category).exclude(pk=product.pk)[:4] if product.category else []
    wa_text = quote(f"Bonjour, je suis intéressé(e) par : {product.name} ({product.price} DH)")
    return render(request, "store/product_detail.html", {
        "p": product, "related": related,
        "wa_url": f"https://wa.me/{settings.WHATSAPP_NUMBER}?text={wa_text}",
    })


# ---------- Comptes ----------
def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Bienvenue {user.first_name} ! Votre compte a été créé.")
        return redirect("home")
    return render(request, "accounts/register.html", {"form": form})


@login_required
def after_login(request):
    return redirect("dash_home" if request.user.is_staff else "account")


# ---------- Panier ----------
def cart_detail(request):
    cart = Cart(request)
    return render(request, "store/cart.html", {"items": cart.items(), "total": cart.total()})


@require_POST
def cart_add(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    if not product.in_stock:
        messages.error(request, "Cet article est en rupture de stock.")
    else:
        Cart(request).add(product, request.POST.get("quantity", 1))
        messages.success(request, f"« {product.name} » ajouté au panier.")
    return redirect(request.POST.get("next") or "cart_detail")


@require_POST
def cart_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    Cart(request).set(product, request.POST.get("quantity", 1))
    return redirect("cart_detail")


@require_POST
def cart_remove(request, pk):
    Cart(request).remove(pk)
    return redirect("cart_detail")


# ---------- Commande ----------
@login_required
def checkout(request):
    cart = Cart(request)
    items = cart.items()
    if not items:
        messages.info(request, "Votre panier est vide.")
        return redirect("product_list")

    initial = {"full_name": request.user.get_full_name(),
               "phone": normalize_phone(request.user.username)}
    form = CheckoutForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            order = form.save(commit=False)
            order.user = request.user
            order.total = cart.total()
            order.save()
            for i in items:
                p = i["product"]
                OrderItem.objects.create(order=order, product=p, product_name=p.name,
                                         price=p.price, quantity=i["quantity"])
                p.stock = max(0, p.stock - i["quantity"])
                p.save(update_fields=["stock"])
        cart.clear()
        return redirect("order_success", pk=order.pk)
    return render(request, "store/checkout.html", {"form": form, "items": items, "total": cart.total()})


@login_required
def order_success(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    lines = [f"Bonjour, je viens de passer la commande #{order.pk} :"]
    lines += [f"- {it.quantity} x {it.product_name} ({it.price} DH)" for it in order.items.all()]
    lines += [f"Total : {order.total} DH", f"Nom : {order.full_name}", f"Ville : {order.city}"]
    wa_url = f"https://wa.me/{settings.WHATSAPP_NUMBER}?text={quote(chr(10).join(lines))}"
    return render(request, "store/order_success.html", {"order": order, "wa_url": wa_url})


@login_required
def my_orders(request):
    orders = request.user.orders.prefetch_related("items")
    return render(request, "store/my_orders.html", {"orders": orders})


# ---------- Suivi de commande ----------
TRACK_STEPS = [("pending", "Commande reçue"), ("confirmed", "Confirmée"),
               ("shipped", "Expédiée"), ("delivered", "Livrée")]


def track_order(request):
    form = TrackForm(request.GET or None)
    order = steps = None
    if request.GET and form.is_valid():
        o = Order.objects.prefetch_related("items").filter(pk=form.cleaned_data["order"]).first()
        if o and normalize_phone(o.phone) == normalize_phone(form.cleaned_data["phone"]):
            order = o
            keys = [k for k, _ in TRACK_STEPS]
            reached = keys.index(o.status) if o.status in keys else -1
            steps = [{"label": lbl, "done": i <= reached} for i, (k, lbl) in enumerate(TRACK_STEPS)]
        else:
            form.add_error(None, "Aucune commande trouvée avec ce numéro et ce téléphone.")
    recent = request.user.orders.all()[:5] if request.user.is_authenticated else []
    return render(request, "store/track.html", {"form": form, "order": order, "steps": steps, "recent": recent})


@login_required
def account(request):
    if request.user.is_staff:
        return redirect("dash_home")
    return render(request, "accounts/account.html", {
        "phone": normalize_phone(request.user.username),
        "orders_count": request.user.orders.count(),
    })
