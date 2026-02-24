
# Register your models here.
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        (None, {'fields': ('is_blocked',)}),  # Ajout du champ "is_blocked"
    )
    list_display = UserAdmin.list_display + ('is_blocked',)  # Ajout à la liste des colonnes
