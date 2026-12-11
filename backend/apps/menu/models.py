import uuid
from django.db import models
from django.core.exceptions import ValidationError
from django.utils.text import slugify
from apps.restaurants.models import Restaurant

class MenuCategory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='menu_categories')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['display_order', 'name']
        unique_together = ('restaurant', 'name')

    def __str__(self):
        return f"{self.restaurant.name} - {self.name}"


class FoodItem(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='food_items')
    category = models.ForeignKey(MenuCategory, on_delete=models.RESTRICT, related_name='items')
    name = models.CharField(max_length=200, db_index=True)
    slug = models.SlugField(max_length=255, blank=True)
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='food_items/', blank=True, null=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    is_vegetarian = models.BooleanField(default=True)
    is_vegan = models.BooleanField(default=False)
    is_available = models.BooleanField(default=True, db_index=True)
    preparation_time = models.PositiveIntegerField(default=20, help_text="Estimated minutes")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['category', 'name']

    def clean(self):
        # Validate that category belongs to the same restaurant
        if self.category and self.category.restaurant_id != self.restaurant_id:
            raise ValidationError({'category': "Selected category does not belong to this restaurant."})
        if self.price < 0:
            raise ValidationError({'price': "Price cannot be negative."})

    def save(self, *args, **kwargs):
        self.clean()
        if not self.slug:
            self.slug = slugify(f"{self.restaurant.slug}-{self.name}")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} (₹{self.price}) - {self.restaurant.name}"

