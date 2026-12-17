from django.contrib.auth.backends import ModelBackend

from .phone import normalize_phone


class PhoneOrUsernameBackend(ModelBackend):
    """Connexion avec le numéro de téléphone (quel que soit son format) ou le nom d'utilisateur."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        phone = normalize_phone(username)
        return super().authenticate(request, username=phone or username, password=password, **kwargs)
