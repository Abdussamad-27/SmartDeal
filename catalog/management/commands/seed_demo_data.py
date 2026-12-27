import random
from datetime import timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone
from catalog.models import Product, PlatformListing, PriceHistory
from catalog.services.mock_provider import MOCK_CATALOG
from catalog.services.url_normalizer import normalize_url
from catalog.services.noise_filter import is_noisy_listing


def _set_if_exists(model_fields: set, data: dict, field: str, value):
    """Helper to only pass fields that exist on your Step 3 model."""
    if field in model_fields:
        data[field] = value


class Command(BaseCommand):
    help = "Seed SmartDeal MySQL database with demo products, listings, and price history."

    def handle(self, *args, **options):
        product_fields = {f.name for f in Product._meta.get_fields()}
        listing_fields = {f.name for f in PlatformListing._meta.get_fields()}
        history_fields = {f.name for f in PriceHistory._meta.get_fields()}

        created_products = 0
        created_listings = 0
        created_history = 0
        now = timezone.now()

        for entry in MOCK_CATALOG:
            name = entry["canonical_name"]
            prod_lookup = {"name": name} if "name" in product_fields else {"title": name}
            prod_defaults = {}
            _set_if_exists(product_fields, prod_defaults, "brand", entry["brand"])
            _set_if_exists(product_fields, prod_defaults, "category", entry["category"])
            _set_if_exists(product_fields, prod_defaults, "sku", entry["sku"])

            product, p_created = Product.objects.get_or_create(**prod_lookup, defaults=prod_defaults)
            if p_created:
                created_products += 1

            for item in entry["listings"]:
                noisy, reason = is_noisy_listing(item.title, query=name)
                if noisy:
                    self.stdout.write(self.style.WARNING(f"  [Filtered Noise] {item.title} ({reason})"))
                    continue

                clean_url = normalize_url(item.url)
                list_lookup = {"product": product, "url": clean_url} if "url" in listing_fields else {"product": product, "platform": item.platform}
                list_defaults = {}
                _set_if_exists(listing_fields, list_defaults, "platform", item.platform)
                _set_if_exists(listing_fields, list_defaults, "title", item.title)
                _set_if_exists(listing_fields, list_defaults, "price", Decimal(str(item.price)))
                _set_if_exists(listing_fields, list_defaults, "current_price", Decimal(str(item.price)))
                _set_if_exists(listing_fields, list_defaults, "mrp", Decimal(str(item.mrp)))
                _set_if_exists(listing_fields, list_defaults, "in_stock", item.in_stock)
                _set_if_exists(listing_fields, list_defaults, "rating", item.rating)
                _set_if_exists(listing_fields, list_defaults, "url", clean_url)
                _set_if_exists(listing_fields, list_defaults, "normalized_url", clean_url)

                listing, l_created = PlatformListing.objects.update_or_create(**list_lookup, defaults=list_defaults)
                if l_created:
                    created_listings += 1

                # Seed 7 days of simulated price history
                if not PriceHistory.objects.filter(listing=listing).exists() if "listing" in history_fields else True:
                    for days_ago in range(6, -1, -1):
                        fluctuation = random.randint(-1500, 2000) if days_ago > 0 else 0
                        hist_price = max(Decimal("1000.00"), Decimal(str(item.price)) + Decimal(str(fluctuation)))
                        h_data = {}
                        _set_if_exists(history_fields, h_data, "listing", listing)
                        _set_if_exists(history_fields, h_data, "product", product)
                        _set_if_exists(history_fields, h_data, "price", hist_price)
                        _set_if_exists(history_fields, h_data, "recorded_at", now - timedelta(days=days_ago))
                        _set_if_exists(history_fields, h_data, "timestamp", now - timedelta(days=days_ago))
                        PriceHistory.objects.create(**h_data)
                        created_history += 1

        self.stdout.write(self.style.SUCCESS(
            f"Done! Created {created_products} products, {created_listings} listings, "
            f"and {created_history} price history records."
        ))
