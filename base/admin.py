from django.contrib import admin
from .models import Region, Town, News, Event, Logo, ChampionshipLogo, Notification

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("id", "type")
    list_display_links = ("id", "type")

@admin.register(ChampionshipLogo)
class ChampionshipLogoAdmin(admin.ModelAdmin):
    list_display = ("id", "image")
    list_display_links = ("id", "image")


@admin.register(Logo)
class LogoAdmin(admin.ModelAdmin):
    list_display = ("id", "image")
    list_display_links = ("id", "image")

@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    list_display_links = ("id", "name")
    search_fields = ("name",)


@admin.register(Town)
class TownAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "region")
    list_display_links = ("id", "name")
    search_fields = ("name",)
    list_filter = ("region",)

@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ("id", "title",)
    list_display_links = ("id", "title")
    search_fields = ("title",)

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "start_date", "end_date")
    list_display_links = ("id", "title")
    search_fields = ("title",)


