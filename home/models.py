from django.db import models
from django.utils.text import slugify
from django.conf import settings
from tinymce.models import HTMLField
from .managers import ArticleManager
# Create your models here.

class Article(models.Model):
    title = models.CharField(max_length=100)
    content = HTMLField()
   
    slug = models.SlugField(unique=True)
    published_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    is_deleted = models.BooleanField(default=False)
 

    objects = ArticleManager()
    adminobjects = models.Manager()

    def __str__(self):
        return f'{self.slug} - {self.updated_date}'

    def save(self, *args, **kwargs):
        if not self.slug:
            slug = slugify(self.title)
            # Check for slug uniqueness, append number if needed
            base_slug = slug
            counter = 1
            while Article.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)
    
    def delete(self, *args, **kwargs):
        self.is_deleted = True
        self.save()
    
    def recover(self):
        self.is_deleted = False
        self.save()


class Payment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]
    
    transaction_id = models.CharField(max_length=100, unique=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    esewa_ref_id = models.CharField(max_length=100, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    description = models.TextField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Payment {self.transaction_id} - {self.amount} - {self.status}"
    
    def mark_completed(self, ref_id):
        self.status = 'completed'
        self.esewa_ref_id = ref_id
        self.save()
    
    def mark_failed(self):
        self.status = 'failed'
        self.save()

