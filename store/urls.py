from django.contrib.auth import views as auth_views
from django.urls import path

from . import dashboard_views as d
from . import views
from .forms import AdminLoginForm, LoginForm

urlpatterns = [
    # Vitrine (clients)
    path("", views.home, name="home"),
    path("produits/", views.product_list, name="product_list"),
    path("recherche/suggestions/", views.search_suggest, name="search_suggest"),
    path("produit/<slug:slug>/", views.product_detail, name="product_detail"),
    path("panier/", views.cart_detail, name="cart_detail"),
    path("panier/ajouter/<int:pk>/", views.cart_add, name="cart_add"),
    path("panier/modifier/<int:pk>/", views.cart_update, name="cart_update"),
    path("panier/retirer/<int:pk>/", views.cart_remove, name="cart_remove"),
    path("commande/", views.checkout, name="checkout"),
    path("commande/<int:pk>/confirmation/", views.order_success, name="order_success"),
    path("mes-commandes/", views.my_orders, name="my_orders"),
    path("suivi/", views.track_order, name="track_order"),
    path("compte/", views.account, name="account"),

    # Comptes
    path("compte/inscription/", views.register, name="register"),
    path("compte/connexion/", auth_views.LoginView.as_view(
        template_name="accounts/login.html", authentication_form=LoginForm,
        redirect_authenticated_user=True), name="login"),
    path("compte/deconnexion/", auth_views.LogoutView.as_view(), name="logout"),
    path("compte/redirection/", views.after_login, name="after_login"),

    # Espace admin
    path("gestion/connexion/", auth_views.LoginView.as_view(
        template_name="dashboard/login.html", authentication_form=AdminLoginForm,
        next_page="dash_home", redirect_authenticated_user=True), name="dash_login"),
    path("gestion/", d.home, name="dash_home"),
    path("gestion/articles/", d.products, name="dash_products"),
    path("gestion/articles/ajouter/", d.product_create, name="dash_product_create"),
    path("gestion/articles/<int:pk>/modifier/", d.product_edit, name="dash_product_edit"),
    path("gestion/articles/<int:pk>/supprimer/", d.product_delete, name="dash_product_delete"),
    path("gestion/categories/", d.categories, name="dash_categories"),
    path("gestion/categories/ajouter/", d.category_create, name="dash_category_create"),
    path("gestion/categories/<int:pk>/modifier/", d.category_edit, name="dash_category_edit"),
    path("gestion/categories/<int:pk>/supprimer/", d.category_delete, name="dash_category_delete"),
    path("gestion/marques/", d.brands, name="dash_brands"),
    path("gestion/marques/ajouter/", d.brand_create, name="dash_brand_create"),
    path("gestion/marques/<int:pk>/modifier/", d.brand_edit, name="dash_brand_edit"),
    path("gestion/marques/<int:pk>/supprimer/", d.brand_delete, name="dash_brand_delete"),
    path("gestion/commandes/", d.orders, name="dash_orders"),
    path("gestion/commandes/<int:pk>/", d.order_detail, name="dash_order_detail"),
    path("gestion/clients/", d.clients, name="dash_clients"),
]
