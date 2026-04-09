from django.contrib import admin
from .models import Article, Payment

# Register your models here.

@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'published_date', 'updated_date', 'is_deleted')
    list_filter = ('is_deleted', 'published_date')
    search_fields = ('title', 'slug')
    prepopulated_fields = {'slug': ('title',)}


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('transaction_id', 'amount', 'user', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('transaction_id', 'esewa_ref_id')
    readonly_fields = ('transaction_id', 'esewa_ref_id', 'created_at', 'updated_at')
    
    fieldsets = (
        ('Transaction Information', {
            'fields': ('transaction_id', 'amount', 'description')
        }),
        ('Payment Status', {
            'fields': ('status', 'esewa_ref_id')
        }),
        ('User Information', {
            'fields': ('user',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )