from django.contrib import admin

from base.models import Championship
from django.contrib import admin



@admin.register(Championship)
class ChampionshipAdmin(admin.ModelAdmin):
    list_display = ('id','title','description')