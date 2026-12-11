from django.conf import settings

from .cart import Cart
from .models import Category


def site(request):
    return {
        "SITE_NAME": settings.SITE_NAME,
        "SITE_TAGLINE": settings.SITE_TAGLINE,
        "WHATSAPP_NUMBER": settings.WHATSAPP_NUMBER,
        "WHATSAPP_DISPLAY": settings.WHATSAPP_DISPLAY,
        "CONTACT_EMAIL": settings.CONTACT_EMAIL,
        "nav_categories": Category.objects.all()[:8],
        "cart_count": len(Cart(request)),
    }
