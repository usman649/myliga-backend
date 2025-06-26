from django.contrib import admin
from .models import User, OTP
from django.contrib.auth.hashers import make_password

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("id", "first_name", "last_name", "phone_number", "role", "is_verified")
    list_display_links = ("id", "first_name", "last_name")
    search_fields = ("first_name", "last_name", "phone_number", "email")
    list_filter = ("role", "is_verified", 'town')

    def save_model(self, request, obj, form, change):
        password = form.cleaned_data.get('password')
        if password and not change or form.initial['password'] != password:
            obj.password = make_password(password)
        super().save_model(request, obj, form, change)

@admin.register(OTP)
class OTPAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "otp_code", "expire_at", "count_attempts")
    list_display_links = ("id", "user")
    list_filter = ("expire_at", "count_attempts")
    
    def has_add_permission(self, request):
        return False