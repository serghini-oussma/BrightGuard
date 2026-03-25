from django.contrib import admin
from .models import CustomUser

class CustomUserAdmin(admin.ModelAdmin):
    """Configuration de l'affichage des utilisateurs dans l'admin"""
    list_display = ('email', 'first_name', 'last_name', 'address', 'created_at', 'is_staff')
    list_filter = ('is_staff', 'is_superuser', 'created_at')
    search_fields = ('email', 'first_name', 'last_name')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Infos Compte', {
            'fields': ('email', 'password')
        }),
        ('Infos Personnelles', {
            'fields': ('first_name', 'last_name', 'address')
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at', 'last_login'),
            'classes': ('collapse',)
        }),
    )

# Enregistrer le modèle dans l'admin
admin.site.register(CustomUser, CustomUserAdmin)
