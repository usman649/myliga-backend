from rest_framework import serializers
from .models import Region, Town, News, Event, Notification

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