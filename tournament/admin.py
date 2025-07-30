from django.contrib import admin
from .models import Championship, Club, Match, ClubRating, UserToClubRequest, ClubToChampionshipRequest, Group, ChampionshipFormat, MatchDateChangeRequest

@admin.register(MatchDateChangeRequest)
class MatchDateChangeRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "match", "club", "requested_date", "status")
    list_display_links = ("id", "match", "club")

@admin.register(ChampionshipFormat)
class ChampionshipFormatAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    list_display_links = ("id", "name")

@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    list_display_links = ("id", "name")

@admin.register(Championship)
class ChampionshipAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "start_date", "end_date")
    list_display_links = ("id", "name")
    search_fields = ("name",)

@admin.register(Club)
class ClubAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "town", "region")
    list_display_links = ("id", "name")
    search_fields = ("name",)
    list_filter = ("town", "region")

@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ("id", "host_club", "guest_club", "championship", "match_date")
    list_display_links = ("id", "host_club", "guest_club")
    search_fields = ("host_club__name", "guest_club__name", "championship__name")
    list_filter = ("championship",)

@admin.register(ClubRating)
class ClubRatingAdmin(admin.ModelAdmin):
    list_display = ("id", "club", "championship", "points", "matches_played", "wins", "draws", "losses")
    list_display_links = ("id", "club")
    search_fields = ("club__name", "championship__name")
    list_filter = ("championship",)

@admin.register(UserToClubRequest)
class UserToClubRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "club", "status")
    list_display_links = ("id", "user", "club")
    search_fields = ("user__username", "club__name")
    list_filter = ("status",)

@admin.register(ClubToChampionshipRequest)
class ClubToChempionshipRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "club", "championship", "status")
    list_display_links = ("id", "club", "championship")
    search_fields = ("club__name", "championship__name")
    list_filter = ("status",)


