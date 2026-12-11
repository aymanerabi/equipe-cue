from django.contrib import admin

from .models import Brand, Category, Order, OrderItem, Product, ProductImage


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    inlines = [ProductImageInline]
    list_display = ("name", "game", "category", "brand", "price", "stock", "is_active", "is_featured")
    list_filter = ("game", "category", "brand", "is_active", "is_featured")
    list_editable = ("price", "stock", "is_active", "is_featured")
    search_fields = ("name",)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "full_name", "phone", "city", "total", "status", "created_at")
    list_filter = ("status",)
    inlines = [OrderItemInline]


admin.site.register(Category)
admin.site.register(Brand)
