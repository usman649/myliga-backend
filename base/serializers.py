from base.models import Championship, Order, SubscriptionPlan, Tournament, News
from rest_framework import serializers
from rest_framework.serializers import ModelSerializer
from django.conf import settings

from exceptions.error_exeptions import CustomApiException
from exceptions.error_messages import ErrorCodes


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


class OrderCreateSerializer(serializers.Serializer):
    order_type = serializers.ChoiceField(choices=Order.ORDER_TYPES)
    plan_id = serializers.IntegerField(required=False, allow_null=True)
    tournament_id = serializers.IntegerField(required=False, allow_null=True)

    def validate(self, attrs):
        order_type = attrs.get('order_type')

        if order_type == 'subscription' and not attrs.get('plan_id'):
            raise serializers.ValidationError("Obuna uchun plan_id yuborilishi shart.")

        if order_type == 'tournament' and not attrs.get('tournament_id'):
            raise serializers.ValidationError("Turnir uchun tournament_id yuborilishi shart.")

        return attrs


class SubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubscriptionPlan
        fields = [
            "id", "name", "duration", "price","description"
        ]

class TournamentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tournament
        fields = [
            "id",
            "title",
            "description",
            "entry_fee",
            "start_date",
            "is_active",
            "image"
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get('request')
        language = 'ru'
        if request and request.META.get('HTTP_ACCEPT_LANGUAGE') in settings.MODELTRANSLATION_LANGUAGES:
            language = request.META.get('HTTP_ACCEPT_LANGUAGE')
        self.fields["title"] = serializers.CharField(source=f'title_{language}')
        self.fields["description"] = serializers.CharField(source=f'description_{language}')



class NewsSerializer(serializers.ModelSerializer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get('request')
        language = 'ru'
        if request and request.META.get('HTTP_ACCEPT_LANGUAGE') in settings.MODELTRANSLATION_LANGUAGES:
            language = request.META.get('HTTP_ACCEPT_LANGUAGE')
        self.fields["title"] = serializers.CharField(source=f'title_{language}')
        self.fields["description"] = serializers.CharField(source=f'description_{language}')

    class Meta:
        model = News
        fields = (
            'id',
            'title',
            'description',
            'image',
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
