# from django.db import models

# # Create your models here.


from django.db import models


class Product(models.Model):
    name = models.CharField(max_length=255)
    normalized_query = models.CharField(max_length=255, db_index=True, unique=True)
    category = models.CharField(max_length=100, default='General')
    image_url = models.URLField(max_length=500, blank=True, default='')
    review_pros = models.JSONField(default=list, blank=True)
    review_cons = models.JSONField(default=list, blank=True)
    last_fetched_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'products'
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class PlatformListing(models.Model):
    PLATFORM_CHOICES = [
        ('Amazon', 'Amazon'),
        ('Flipkart', 'Flipkart'),
        ('Myntra', 'Myntra'),
        ('Croma', 'Croma'),
        ('Reliance Digital', 'Reliance Digital'),
    ]

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='listings',
    )
    platform = models.CharField(max_length=50, choices=PLATFORM_CHOICES, db_index=True)
    title = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    mrp = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    review_count = models.PositiveIntegerField(default=0)
    in_stock = models.BooleanField(default=True)
    product_url = models.URLField(max_length=1000)
    is_best_deal = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'platform_listings'
        indexes = [
            models.Index(fields=['product', 'platform']),
            models.Index(fields=['price']),
        ]
        unique_together = ('product', 'platform')

    def __str__(self):
        return f"{self.platform} - {self.title} (Rs. {self.price})"


class PriceHistory(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='price_history',
    )
    platform = models.CharField(max_length=50, db_index=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    recorded_at = models.DateTimeField(db_index=True)

    class Meta:
        db_table = 'price_history'
        indexes = [
            models.Index(fields=['product', 'recorded_at']),
        ]
        ordering = ['recorded_at']

    def __str__(self):
        return f"{self.product.name} | {self.platform} | Rs. {self.price}"


class WishlistItem(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='wishlist_items',
    )
    session_key = models.CharField(max_length=64, default='demo-user', db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'wishlist'
        unique_together = ('product', 'session_key')
        ordering = ['-created_at']

    def __str__(self):
        return f"Wishlist: {self.product.name}"


class PriceAlert(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='price_alerts',
    )
    target_price = models.DecimalField(max_digits=10, decimal_places=2)
    email = models.EmailField(blank=True, default='')
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'price_alerts'
        ordering = ['-created_at']

    def __str__(self):
        return f"Alert: {self.product.name} <= Rs. {self.target_price}"
