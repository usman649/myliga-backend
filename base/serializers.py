from rest_framework import serializers
from .models import Region, Town, News, Event, Notification
from exceptions.error_exceptions import CustomApiException
from exceptions.error_messages import ErrorCodes
from .models import Logo


class LogoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Logo
        fields = (
            'id',
            'image',
        )

class RegionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Region
        fields = (
            'id',
            'name'
        )

class TownSerializer(serializers.ModelSerializer):
    class Meta:
        model = Town
        fields = (
            'id',
            'name',
            'region'
        )

class NewsSerializer(serializers.ModelSerializer):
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