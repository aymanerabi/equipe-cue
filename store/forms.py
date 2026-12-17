from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import Brand, Category, Order, Product
from .phone import normalize_phone


class StyledMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            if isinstance(f.widget, forms.CheckboxInput):
                f.widget.attrs.setdefault("class", "checkbox")
            else:
                f.widget.attrs.setdefault("class", "input")


class RegisterForm(StyledMixin, UserCreationForm):
    """Inscription avec le numéro de téléphone (il sert d'identifiant)."""
    first_name = forms.CharField(label="Prénom", max_length=150)
    last_name = forms.CharField(label="Nom", max_length=150)
    phone = forms.CharField(label="Téléphone", max_length=20,
                            widget=forms.TextInput(attrs={"inputmode": "tel", "placeholder": "06... ou 07...",
                                                          "autocomplete": "tel"}))
    email = forms.EmailField(label="Email (optionnel)", required=False)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("first_name", "last_name", "phone", "email")

    def clean_phone(self):
        phone = normalize_phone(self.cleaned_data["phone"])
        if not phone:
            raise forms.ValidationError("Numéro marocain invalide (ex : 0612345678).")
        if User.objects.filter(username=phone).exists():
            raise forms.ValidationError("Un compte existe déjà avec ce numéro. Connectez-vous.")
        return phone

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").lower()
        if email and User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Un compte existe déjà avec cet email.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data["phone"]
        if commit:
            user.save()
        return user


class LoginForm(StyledMixin, AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Téléphone"
        self.fields["username"].widget.attrs.update(
            {"placeholder": "06... ou 07...", "inputmode": "tel", "autocomplete": "tel"})
        self.fields["password"].label = "Mot de passe"
        self.error_messages["invalid_login"] = "Téléphone ou mot de passe incorrect."


class TrackForm(StyledMixin, forms.Form):
    order = forms.IntegerField(label="Numéro de commande", min_value=1,
                               widget=forms.NumberInput(attrs={"placeholder": "Ex : 12", "inputmode": "numeric"}))
    phone = forms.CharField(label="Téléphone utilisé pour la commande", max_length=20,
                            widget=forms.TextInput(attrs={"placeholder": "06... ou 07...", "inputmode": "tel"}))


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
