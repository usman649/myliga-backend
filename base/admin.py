from django.contrib import admin

from base.models import Championship, Order, SubscriptionPlan, UserSubscription, Tournament, TournamentParticipant, News
from django.contrib import admin



@admin.register(Championship)
class ChampionshipAdmin(admin.ModelAdmin):
    list_display = ('id','title','description')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id','user', 'tournament', 'plan')

@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ('id','name','duration_years', 'price')

@admin.register(Tournament)
class TournamentAdmin(admin.ModelAdmin):
    list_display = ('id','title','start_date', 'is_active')

@admin.register(TournamentParticipant)
class TournamentParticipantAdmin(admin.ModelAdmin):
    list_display = ('id','user','tournament', 'joined_at')

@admin.register(UserSubscription)
class UserSubscriptionAdmin(admin.ModelAdmin):
    list_display = ('id','user', 'plan')


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ("id", "title",)
    list_display_links = ("id", "title")
    search_fields = ("title",)
