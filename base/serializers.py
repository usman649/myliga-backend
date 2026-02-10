from rest_framework.serializers import ModelSerializer

from base.models import Championship
from rest_framework import serializers
from rest_framework.serializers import ModelSerializer
from django.conf import settings
from django.db import transaction

class ChampionshipSerializers(ModelSerializer):
    image = serializers.ImageField(required=False)

    class Meta:
        model = Championship
        fields = [
            "id", "title", "description", "image",'created_at']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get("request")
        language = 'ru'
        if request and request.META.get('HTTP_ACCEPT_LANGUAGE') in settings.MODELTRANSLATION_LANGUAGES:
            language = request.META.get('HTTP_ACCEPT_LANGUAGE')
        self.fields['title'] = serializers.CharField(source=f'title_{language}')
        self.fields['description'] = serializers.CharField(source=f'description_{language}')