from django.contrib import admin
from .models import Product, PlatformListing, PriceHistory, WishlistItem, PriceAlert


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'category', 'normalized_query', 'last_fetched_at')
    search_fields = ('name', 'normalized_query', 'category')


@admin.register(PlatformListing)
class PlatformListingAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'platform', 'price', 'rating', 'in_stock', 'is_best_deal')
    list_filter = ('platform', 'in_stock', 'is_best_deal')


@admin.register(PriceHistory)
class PriceHistoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'platform', 'price', 'recorded_at')
    list_filter = ('platform',)


@admin.register(WishlistItem)
class WishlistItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'session_key', 'created_at')


@admin.register(PriceAlert)
class PriceAlertAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'target_price', 'email', 'is_active', 'created_at')
    list_filter = ('is_active',)
