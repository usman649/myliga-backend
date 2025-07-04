from rest_framework import serializers
from .models import Championship, Club, ClubRating, Match, UserToClubRequest, ClubToChampionshipRequest, ChampionshipFormat
from authentication.serializers import UserSerializer
from base.serializers import PaginationSerializer, TownSerializer, RegionSerializer
from exceptions.error_exceptions import CustomApiException
from exceptions.error_messages import ErrorCodes
from .models import TOURNAMENT_STATUS_CHOICES


class ChampionshipClubTableSerializer(serializers.ModelSerializer):
    class Meta:
        model = Club
        fields = (
            "id",
            "name",
            "logo"
        )

class ChampionshipClubRatingTableSerializer(serializers.ModelSerializer):
    club = ChampionshipClubTableSerializer(read_only=True)
    class Meta:
        model = ClubRating
        fields = (
            "id",
            "club",
            "position",
            "points",
            "matches_played",
            "wins",
            "draws",
            "losses",
            "goals_scored",
            "goals_conceded",
            "goal_difference"
        )

class ChampionshipClubSerializer(serializers.ModelSerializer):

    class Meta:
        model = Club
        fields = (
            "id",
            "name",
            "logo",
            "region",
            "town",
            "rating",
        )

class ChampionshipClubRatingSerializer(serializers.ModelSerializer):
    club = ChampionshipClubSerializer(read_only=True)
    class Meta:
        model = ClubRating
        fields = (
            "id",
            "club",
            "points",
            "matches_played",
            "wins",
            "draws",
            "losses",
            "goals_scored",
            "goals_conceded",
            "goal_difference"
        )

class ChampionshipFormatSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChampionshipFormat
        fields = (
            "id",
            "name",
            "description"
        )

class ChampionshipSerializer(serializers.ModelSerializer):
    class Meta:
        model = Championship
        fields = (
            'id',
            'region',
            'town',
            'name',
            'status'
        )

class ChampionshipUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Championship
        fields = (
            "id",
            "region",
            "town",
            "name",
            "description",
            "participants_quantity",
            "championship_format",
            "start_date",
            "end_date",
            "status"
        )

class ChapmionshipCreateSerializer(serializers.ModelSerializer):
    organizer = UserSerializer(read_only=True)
    class Meta:
        model = Championship
        fields = (
            "id",
            "organizer",
            "region",
            "town",
            "name",
            "description",
            "participants_quantity",
            "championship_format",
            "start_date",
            "end_date",
        )

class ChampionshipDetailSerializer(serializers.ModelSerializer):
    organizer = UserSerializer(read_only=True)

    class Meta:
        model = Championship
        fields = (
            'id',
            'organizer',
            'region',
            'town',
            'name',
            'description',
            'rules',
            'participants_quantity',
            'championship_format',
            'start_date',
            'end_date',
            'status'
        )

class ChampionshipMatchParamSerializer(PaginationSerializer):
    status = serializers.BooleanField(required=False)

class ClubChampionshipParamSerializer(PaginationSerializer):
    status = serializers.ChoiceField(
        choices=TOURNAMENT_STATUS_CHOICES,
        required=False
    )

class ChampionshipsParamSerializer(PaginationSerializer):
    q = serializers.CharField(
        required=False,
    )
    region = serializers.CharField(
        required=False,
        allow_blank=False
    )
    status = serializers.ChoiceField(
        choices=TOURNAMENT_STATUS_CHOICES,
        required=False
    )

class ClubSerializer(serializers.ModelSerializer):
    town = TownSerializer(read_only=True)
    region = RegionSerializer(read_only=True)
    user_position = serializers.SerializerMethodField()

    class Meta:
        model = Club
        fields = (
            'id',
            'user_position',
            'name',
            'town',
            'region',
            'logo',
            'short_description',
            'rating',
        )

    def get_user_position(self, obj):
        user = self.context["request"].user
        return getattr(user, "field_position", None)
    
class ClubUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Club
        fields = (
            "id",
            "name",
            "town",
            "region",
            "logo",
            "short_description",
            "description",
            "rating"
        )

class ClubCreateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Club
        fields = (
            "id",
            "admin",
            "name",
            "town",
            "region",
            "logo",
            "short_description",
            "description"
        )

class ClubDetailSerializer(serializers.ModelSerializer):
    town = TownSerializer(read_only=True)
    region = RegionSerializer(read_only=True)
    user_position = serializers.SerializerMethodField()


    class Meta:
        model = Club
        fields = (
            'id',
            'name',
            'user_position',
            'town',
            'region',
            'logo',
            'description',
            'rating'
        )

    def get_user_position(self, obj):
        user = self.context["request"].user
        if obj.members.filter(id=user.id).exists():
            return getattr(user, "field_position", None)
        

class MatchSerializer(serializers.ModelSerializer):
    host_club = ClubSerializer(read_only=True)
    guest_club = ClubSerializer(read_only=True)
    championship = ChampionshipSerializer(read_only=True)
    yellow_card_players = UserSerializer(many=True, read_only=True)
    red_card_players = UserSerializer(many=True, read_only=True)

    class Meta:
        model = Match
        fields = (
            'id',
            'host_club',
            'guest_club',
            'championship',
            'match_date',
            'host_team_score',
            'guest_team_score',
            'yellow_card_players',
            'red_card_players',
            'is_completed'
        )

class MatchUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Match
        fields = (
            "id",
            "host_club",
            "guest_club",
            "match_date",
            "host_team_score",
            "guest_team_score",
            "is_completed"
        )

class ClubMatchSerializer(serializers.ModelSerializer):
    host_club = ClubSerializer(read_only=True)
    guest_club = ClubSerializer(read_only=True)
    championship = ChampionshipSerializer(read_only=True)
    class Meta:
        model = Match
        fields = (
            'id',
            'host_club',
            'guest_club',
            'championship',
            'match_date',
            'host_team_score',
            'guest_team_score',
            'is_completed'
        )

class MatchParamSerializer(PaginationSerializer):
    status = serializers.BooleanField(required=False)

class ClubRatingSerializer(serializers.ModelSerializer):
    club = ClubSerializer(read_only=True)
    championship = ChampionshipSerializer(read_only=True)

    class Meta:
        model = ClubRating
        fields = (
            'id',
            'club',
            'championship',
            'points',
            'matches_played',
            'wins',
            'draws',
            'losses',
            'goals_scored',
            'goals_conceded',
            'goal_difference'
        )

class UserToClubRequestSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    club = ClubSerializer(read_only=True)

    class Meta:
        model = UserToClubRequest
        fields = (
            'id',
            'user',
            'club',
            'status'
        )

class UserToClubRequestUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserToClubRequest
        fields = (
            "id",
            "status"
        )

class UserToClubRequestCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserToClubRequest
        fields = (
            "id",
            "user",
            "club"
        )

class ClubToChampionshipRequestSerializer(serializers.ModelSerializer):
    club = ClubSerializer(read_only=True)
    championship = ChampionshipSerializer(read_only=True)

    class Meta:
        model = ClubToChampionshipRequest
        fields = (
            'id',
            'club',
            'championship',
            'status'
        )

class ClubToChampionshipRequestUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClubToChampionshipRequest
        fields = (
            "id",
            "status"
        )

class ClubToChampionshipRequestCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClubToChampionshipRequest
        fields = (
            "id",
            "club",
            "championship"
        )

class ClubsParamSerializer(PaginationSerializer):
    q = serializers.CharField(
        required=False,
    )
    rating = serializers.FloatField(
        required=False,
        allow_null=False
    )
    region = serializers.CharField(
        required=False,
        allow_blank=False
    )

    def validate(self, attrs):
        super().validate(attrs)
        if attrs.get('rating') is not None and attrs['rating'] < 0:
            raise CustomApiException(ErrorCodes.INVALID_INPUT, message="Raating must be a positive number")
        return attrs