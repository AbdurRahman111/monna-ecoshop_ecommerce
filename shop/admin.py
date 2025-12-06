from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import Product, Order, KnowledgeBaseEntry, Profile, Review


from import_export import resources, fields
from import_export.admin import ImportExportModelAdmin
from import_export.widgets import ForeignKeyWidget
from import_export.formats import base_formats
from django.contrib import admin
from .models import KeywordPair


# Unregister the default User admin
admin.site.unregister(User)

# Profile Inline for User admin
class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = 'Profile'
    fk_name = 'user'

# Custom User Admin with Profile inline
class CustomUserAdmin(UserAdmin):
    inlines = (ProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'get_role', 'is_staff')
    list_select_related = ('profile',)
    
    def get_role(self, instance):
        return instance.profile.role
    get_role.short_description = 'Role'
    
    def get_inline_instances(self, request, obj=None):
        if not obj:
            return list()
        return super().get_inline_instances(request, obj)

# Product Admin
class ProductAdmin(admin.ModelAdmin):
    list_display = ('title', 'seller', 'category', 'condition', 'price', 'quantity')
    list_filter = ('category', 'condition', 'seller')
    search_fields = ('title', 'description', 'keywords', 'seller__username')
    readonly_fields = ('seller',)
    fieldsets = (
        (None, {
            'fields': ('seller', 'title', 'description', 'category')
        }),
        ('Details', {
            'fields': ('condition', 'price', 'quantity', 'image', 'keywords')
        }),
    )

# Order Admin
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'product', 'quantity', 'total_price', 'status', 'payment_method', 'created_at')
    list_filter = ('status', 'payment_method', 'delivery_address', 'created_at')
    search_fields = ('user__username', 'product__title', 'id')
    readonly_fields = ('total_price', 'created_at', 'updated_at')
    fieldsets = (
        (None, {
            'fields': ('user', 'product', 'quantity', 'total_price')
        }),
        ('Order Details', {
            'fields': ('status', 'delivery_address', 'payment_method')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

# Knowledge Base Admin
class KnowledgeBaseEntryAdmin(admin.ModelAdmin):
    list_display = ('question', 'category')
    list_filter = ('category',)
    search_fields = ('question', 'answer', 'category')

# Review Admin
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'rating', 'created_at', 'has_seller_response')
    list_filter = ('rating', 'created_at', 'product__seller')
    search_fields = ('product__title', 'user__username', 'comment')
    readonly_fields = ('created_at',)
    
    def has_seller_response(self, obj):
        return bool(obj.seller_response)
    has_seller_response.boolean = True
    has_seller_response.short_description = 'Responded?'

# Register all models
admin.site.register(User, CustomUserAdmin)
admin.site.register(Product, ProductAdmin)
admin.site.register(Order, OrderAdmin)
admin.site.register(KnowledgeBaseEntry, KnowledgeBaseEntryAdmin)
admin.site.register(Review, ReviewAdmin)



class KeywordPairResource(resources.ModelResource):
    class Meta:
        model = KeywordPair
        skip_unchanged = True
        report_skipped = True
        import_id_fields = ('main_keyword', 'complementary_keyword')
        fields = ('main_keyword', 'complementary_keyword', 'category')

class KeywordPairAdmin(ImportExportModelAdmin):
    resource_class = KeywordPairResource
    list_display = ('main_keyword', 'complementary_keyword', 'category')
    list_filter = ('category',)
    search_fields = ('main_keyword', 'complementary_keyword')
    
    # Add Excel format to available formats
    def get_import_formats(self):
        formats = (
            base_formats.XLSX,
            base_formats.CSV,
        )
        return [f for f in formats if f().can_import()]

admin.site.register(KeywordPair, KeywordPairAdmin)