from rest_framework import serializers
from .models import Region, Town, News, Event, Notification, Logo, ChampionshipLogo
from exceptions.error_exceptions import CustomApiException
from exceptions.error_messages import ErrorCodes
from config import settings

class ChampionshipLogoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChampionshipLogo
        fields = (
            'id',
            'image',
        )

class LogoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Logo
        fields = (
            'id',
            'image',
        )

class RegionSerializer(serializers.ModelSerializer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get('request')
        language = 'ru'
        if request and request.META.get('HTTP_ACCEPT_LANGUAGE') in settings.MODELTRANSLATION_LANGUAGES:
            language = request.META.get('HTTP_ACCEPT_LANGUAGE')
        self.fields["name"] = serializers.CharField(source=f'name_{language}')
    class Meta:
        model = Region
        fields = (
            'id',
            'name'
        )

class TownSerializer(serializers.ModelSerializer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get('request')
        language = 'ru'
        if request and request.META.get('HTTP_ACCEPT_LANGUAGE') in settings.MODELTRANSLATION_LANGUAGES:
            language = request.META.get('HTTP_ACCEPT_LANGUAGE')
        self.fields["name"] = serializers.CharField(source=f'name_{language}')
    class Meta:
        model = Town
        fields = (
            'id',
            'name',
            'region'
        )

class NewsSerializer(serializers.ModelSerializer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get('request')
        language = 'ru'
        if request and request.META.get('HTTP_ACCEPT_LANGUAGE') in settings.MODELTRANSLATION_LANGUAGES:
            language = request.META.get('HTTP_ACCEPT_LANGUAGE')
        self.fields["title"] = serializers.CharField(source=f'title_{language}')
        self.fields["short_description"] = serializers.CharField(source=f'short_description_{language}')
        self.fields["description"] = serializers.CharField(source=f'description_{language}')

    class Meta:
        model = News
        fields = (
            'id',
            'title',
            'short_description',
            'description',
            'image'
        )

class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = (
            'id',
            'title',
            'short_description',
            'description',
            'image',
            'start_date',
            'end_date'
        )


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = (
            'id',
            'title',
            'message',
            'is_read',
            'created_at'
        )

class PaginationSerializer(serializers.Serializer):
    page = serializers.IntegerField(
        required=False,
        default=1
    )
    page_size = serializers.IntegerField(
        required=False,
        default=10
    )

    def validate(self, attrs):
        page = attrs.get('page')
        page_size = attrs.get('page_size')
        if page < 0 or page_size < 0:
            raise CustomApiException(ErrorCodes.INVALID_INPUT, message="page or page_size is invalid")
        return super().validate(attrs)