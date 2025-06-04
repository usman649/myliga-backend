from django.contrib import admin
from .models import User

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("id", "first_name", "last_name", "phone_number", "role", "is_active")
    list_display_links = ("id", "first_name", "last_name")
    search_fields = ("first_name", "last_name", "phone_number", "email")
    list_filter = ("role", "is_active", 'town')