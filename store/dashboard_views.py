"""Espace administrateur (/gestion/) — réservé aux comptes is_staff."""
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.models import User
from django.db.models import Count, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DeleteView, UpdateView

from .forms import BrandForm, CategoryForm, OrderStatusForm, ProductForm
from .models import Brand, Category, Order, Product, ProductImage


# ---------- Contrôle d'accès ----------
def staff_required(view):
    @wraps(view)
    @login_required(login_url="dash_login")
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            messages.error(request, "Accès réservé à l'administrateur.")
            return redirect("home")
        return view(request, *args, **kwargs)
    return wrapper


class StaffMixin(LoginRequiredMixin, UserPassesTestMixin):
    login_url = reverse_lazy("dash_login")

    def test_func(self):
        return self.request.user.is_staff

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            messages.error(self.request, "Accès réservé à l'administrateur.")
            return redirect("home")
        return super().handle_no_permission()


class FormMixin(StaffMixin):
    template_name = "dashboard/form.html"
    title = ""
    back_url = ""

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(title=self.title, back_url=reverse(self.back_url))
        return ctx

    def form_valid(self, form):
        messages.success(self.request, "Enregistré avec succès.")
        return super().form_valid(form)


class DelMixin(StaffMixin):
    template_name = "dashboard/confirm_delete.html"
    back_url = ""

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["back_url"] = reverse(self.back_url)
        return ctx

    def form_valid(self, form):
        messages.success(self.request, f"« {self.object} » a été supprimé.")
        return super().form_valid(form)


def crud(model, form_class, list_url, label):
    """Génère les vues Ajouter / Modifier / Supprimer pour un modèle."""
    base = {"model": model, "form_class": form_class,
            "success_url": reverse_lazy(list_url), "back_url": list_url}
    create = type(f"{model.__name__}Create", (FormMixin, CreateView), {**base, "title": f"Ajouter {label}"})
    update = type(f"{model.__name__}Update", (FormMixin, UpdateView), {**base, "title": f"Modifier {label}"})
    delete = type(f"{model.__name__}Delete", (DelMixin, DeleteView),
                  {"model": model, "success_url": reverse_lazy(list_url), "back_url": list_url})
    return create.as_view(), update.as_view(), delete.as_view()


_, _, product_delete = crud(Product, ProductForm, "dash_products", "un article")


class ProductFormMixin(FormMixin):
    model = Product
    form_class = ProductForm
    template_name = "dashboard/product_form.html"
    success_url = reverse_lazy("dash_products")
    back_url = "dash_products"

    def form_valid(self, form):
        response = super().form_valid(form)
        p = self.object
        # Images existantes : légendes + suppression
        for img in p.images.all():
            if self.request.POST.get(f"del_{img.pk}"):
                img.image.delete(save=False)
                img.delete()
                continue
            cap = self.request.POST.get(f"cap_{img.pk}")
            if cap is not None and cap != img.caption:
                img.caption = cap[:150]
                img.save(update_fields=["caption"])
        # Nouvelles images : la 1re devient l'image principale s'il n'y en a pas
        files = list(form.cleaned_data.get("gallery") or [])
        if files and not p.image:
            p.image = files.pop(0)
            p.save(update_fields=["image"])
        start = p.images.count()
        for i, f in enumerate(files):
            ProductImage.objects.create(product=p, image=f, position=start + i)
        return response


class ProductCreate(ProductFormMixin, CreateView):
    title = "Ajouter un article"


class ProductUpdate(ProductFormMixin, UpdateView):
    title = "Modifier l'article"


product_create = ProductCreate.as_view()
product_edit = ProductUpdate.as_view()
category_create, category_edit, category_delete = crud(Category, CategoryForm, "dash_categories", "une catégorie")
brand_create, brand_edit, brand_delete = crud(Brand, BrandForm, "dash_brands", "une marque")


# ---------- Pages ----------
@staff_required
def home(request):
    stats = {
        "products": Product.objects.count(),
        "out_of_stock": Product.objects.filter(stock=0).count(),
        "pending": Order.objects.filter(status="pending").count(),
        "clients": User.objects.filter(is_staff=False).count(),
        "revenue": Order.objects.exclude(status="cancelled").aggregate(s=Sum("total"))["s"] or 0,
    }
    return render(request, "dashboard/home.html", {
        "stats": stats, "recent_orders": Order.objects.select_related("user")[:6],
    })


@staff_required
def products(request):
    q = request.GET.get("q", "").strip()
    qs = Product.objects.select_related("category", "brand").annotate(n_imgs=Count("images"))
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(brand__name__icontains=q))
    return render(request, "dashboard/products.html", {"products": qs, "q": q})


@staff_required
def categories(request):
    return render(request, "dashboard/simple_list.html", {
        "title": "Catégories", "items": Category.objects.annotate(n=Count("products")),
        "img_field": "image", "add_url": "dash_category_create",
        "edit_url": "dash_category_edit", "delete_url": "dash_category_delete",
    })


@staff_required
def brands(request):
    return render(request, "dashboard/simple_list.html", {
        "title": "Marques", "items": Brand.objects.annotate(n=Count("products")),
        "img_field": "logo", "add_url": "dash_brand_create",
        "edit_url": "dash_brand_edit", "delete_url": "dash_brand_delete",
    })


@staff_required
def orders(request):
    status = request.GET.get("statut", "")
    qs = Order.objects.select_related("user")
    if status:
        qs = qs.filter(status=status)
    return render(request, "dashboard/orders.html", {
        "orders": qs, "status": status, "choices": Order.STATUS_CHOICES,
    })


@staff_required
def order_detail(request, pk):
    order = get_object_or_404(Order.objects.prefetch_related("items"), pk=pk)
    form = OrderStatusForm(request.POST or None, instance=order)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Statut mis à jour.")
        return redirect("dash_order_detail", pk=pk)
    return render(request, "dashboard/order_detail.html", {"order": order, "form": form})


@staff_required
def clients(request):
    users = (User.objects.filter(is_staff=False)
             .annotate(n_orders=Count("orders"), spent=Sum("orders__total"))
             .order_by("-date_joined"))
    return render(request, "dashboard/clients.html", {"users": users})
