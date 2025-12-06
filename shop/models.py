from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver




class Product(models.Model):
    CONDITION_CHOICES = [
        ('new', 'New'),
        ('used', 'Used'),
        ('old', 'Old'),
    ]

    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='products')
    title = models.CharField(max_length=255)
    description = models.TextField()
    quantity = models.PositiveIntegerField()
    category = models.CharField(max_length=100)
    condition = models.CharField(max_length=10, choices=CONDITION_CHOICES, default='new')  # ✅ New field
    image = models.ImageField(upload_to='products/')
    keywords = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    def __str__(self):
        return self.title

    
class Order(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Processing', 'Processing'),
        ('Complete', 'Complete'),
        ('Cancelled', 'Cancelled'),
    ]

    DELIVERY_LOCATIONS = [
    	('Kolej Bunga Raya', 'Kolej Bunga Raya'),
    	('Kolej Rafflesia', 'Kolej Rafflesia'),
    	('Kolej Dahlia', 'Kolej Dahlia'),
    	('Unijaya', 'Unijaya'),
    	('Kolej Taz', 'Kolej Taz'),
    	('Kolej Sakura', 'Kolej Sakura'),
    	('Kolej Allamanda', 'Kolej Allamanda'),
    	# Add more if needed
	]
    PAYMENT_CHOICES = [
        ('COD', 'Cash on Delivery'),
        ('DUMMY', 'Dummy Pay'),
        ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='orders')
    quantity = models.PositiveIntegerField(default=1)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    delivery_address = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    delivery_address = models.CharField(max_length=100, choices=DELIVERY_LOCATIONS)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_CHOICES, default='COD')


  
    
    def __str__(self):
        return f"Order #{self.id} by {self.user.username}"

    def save(self, *args, **kwargs):
        self.total_price = self.product.price * self.quantity
        super(Order, self).save(*args, **kwargs) 


class KnowledgeBaseEntry(models.Model):
    question = models.CharField(max_length=500)
    answer = models.TextField()
    category = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.question



class Profile(models.Model):
    ROLE_CHOICES = [
        ('user', 'User'),
        ('seller', 'Seller'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')

    def __str__(self):
        return f"{self.user.username} Profile"

@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
    instance.profile.save()

class Review(models.Model):
    RATING_CHOICES = [(1, '1'), (2, '2'), (3, '3'), (4, '4'), (5, '5')]
    
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='reviews'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reviews'
    )
    rating = models.PositiveSmallIntegerField(choices=RATING_CHOICES, default=5)
    comment = models.TextField()
    seller_response = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = [('product', 'user')]  # Using a set, exactly as in the migration
    
    def __str__(self):
        return f"Review for {self.product.title} by {self.user.username}"
    
    @property
    def seller(self):
        return self.product.seller





class KeywordPair(models.Model):
    main_keyword = models.CharField(max_length=100)
    complementary_keyword = models.CharField(max_length=100)
    category = models.CharField(max_length=100)

    class Meta:
        verbose_name = "Keyword Pair"
        verbose_name_plural = "Keyword Pairs"

    def __str__(self):
        return f"{self.main_keyword} - {self.complementary_keyword}"