from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'balance', 'is_staff', 'date_joined')
    fieldsets = UserAdmin.fieldsets + (
        ('로또 정보', {'fields': ('balance',)}),
    )