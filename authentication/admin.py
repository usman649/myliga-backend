from django.contrib import admin
from .models import User, OTP



@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("id", "full_name", "phone_number","role")
    list_display_links = ("id", "full_name")
    search_fields = ("full_name", "phone_number")
    list_filter = ('town',)

@admin.register(OTP)
class OTPAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "otp_code")
    list_display_links = ("id", "user")

    def has_add_permission(self, request):
        return False

