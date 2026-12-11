from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import Brand, Category, Order, Product


class StyledMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            if isinstance(f.widget, forms.CheckboxInput):
                f.widget.attrs.setdefault("class", "checkbox")
            else:
                f.widget.attrs.setdefault("class", "input")


class RegisterForm(StyledMixin, UserCreationForm):
    first_name = forms.CharField(label="Prénom", max_length=150)
    last_name = forms.CharField(label="Nom", max_length=150)
    email = forms.EmailField(label="Email")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email")
        labels = {"username": "Nom d'utilisateur"}

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Un compte existe déjà avec cet email.")
        return email


class LoginForm(StyledMixin, AuthenticationForm):
    pass


class AdminLoginForm(LoginForm):
    """Connexion réservée aux comptes administrateur (is_staff)."""

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_staff:
            raise forms.ValidationError(
                "Ce compte n'a pas accès à l'espace administrateur.", code="not_staff")


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput(attrs={"accept": "image/*"}))
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single = super().clean
        if isinstance(data, (list, tuple)):
            return [single(d, initial) for d in data if d]
        return [single(data, initial)] if data else []


class ProductForm(StyledMixin, forms.ModelForm):
    gallery = MultipleImageField(
        label="Photos du produit (jusqu'à 8)", required=False,
        help_text="Ajoutez plusieurs photos, en une ou plusieurs fois. "
                  "Si l'image principale est vide, la 1re photo devient l'image principale.")

    def clean_gallery(self):
        files = self.cleaned_data.get("gallery") or []
        if len(files) > 8:
            raise forms.ValidationError("8 photos maximum par envoi.")
        return files

    class Meta:
        model = Product
        fields = ["name", "game", "category", "brand", "price", "old_price", "stock",
                  "image", "gallery", "description", "is_active", "is_featured"]
        labels = {"description": "Texte / description du produit"}
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
            "image": forms.ClearableFileInput(attrs={"accept": "image/*"}),
        }


class CategoryForm(StyledMixin, forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name", "image"]
        widgets = {"image": forms.ClearableFileInput(attrs={"accept": "image/*"})}


class BrandForm(StyledMixin, forms.ModelForm):
    class Meta:
        model = Brand
        fields = ["name", "logo"]
        widgets = {"logo": forms.ClearableFileInput(attrs={"accept": "image/*"})}


class CheckoutForm(StyledMixin, forms.ModelForm):
    class Meta:
        model = Order
        fields = ["full_name", "phone", "city", "address", "note"]
        widgets = {
            "address": forms.Textarea(attrs={"rows": 3}),
            "note": forms.Textarea(attrs={"rows": 2}),
        }


class OrderStatusForm(StyledMixin, forms.ModelForm):
    class Meta:
        model = Order
        fields = ["status"]
