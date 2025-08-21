from rest_framework import serializers
from .models import Championship, Club, ClubRating, Match, UserToClubRequest, ClubToChampionshipRequest, ChampionshipFormat, MatchDateChangeRequest
from authentication.serializers import UserSerializer
from base.serializers import PaginationSerializer, TownSerializer, RegionSerializer
from exceptions.error_exceptions import CustomApiException
from exceptions.error_messages import ErrorCodes
from .models import TOURNAMENT_STATUS_CHOICES, CHAMPIONSHIP_FORMAT_CHOICES
from django.db.models import Q
from config import settings

class ChampionshipClubRemoveSerializer(serializers.Serializer):
    club_id = serializers.IntegerField(required=True)

class ChampionshipClubTableSerializer(serializers.ModelSerializer):
    class Meta:
        model = Club
        fields = (
            "id",
            "name",
            "logo_url"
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
    region = RegionSerializer(read_only=True)
    town = TownSerializer(read_only=True)

    class Meta:
        model = Club
        fields = (
            "id",
            "name",
            "logo_url",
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
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get('request')
        language = 'ru'
        if request and request.META.get('HTTP_ACCEPT_LANGUAGE') in settings.MODELTRANSLATION_LANGUAGES:
            language = request.META.get('HTTP_ACCEPT_LANGUAGE')
        self.fields["name"] = serializers.CharField(source=f'name_{language}')
        self.fields["description"] = serializers.CharField(source=f'description_{language}')

    class Meta:
        model = ChampionshipFormat
        fields = (
            "id",
            "name",
            "description"
        )

class MyChampionshipClubRatingSerializer(serializers.ModelSerializer):
    club = ChampionshipClubSerializer(read_only=True)
    class Meta:
        model = ClubRating
        fields = (
            "id",
            "club",
            "position",
        )
 
class MyChampionshipSerializer(serializers.ModelSerializer):
    region = RegionSerializer(read_only=True)
    town = TownSerializer(read_only=True)
    my_clubs_position = serializers.SerializerMethodField()
    join_request_status = serializers.SerializerMethodField()

    class Meta:
        model = Championship
        fields = (
            'id',
            'region',
            'town',
            'name',
            'logo_url',
            'status',
            'my_clubs_position',
            'join_request_status'

        )

    def get_my_clubs_position(self, obj):
        user = self.context["request"].user
        ratings = ClubRating.objects.filter(Q(club__admin_id=user.id) | Q(club__members__id=user.id), championship_id=obj.id)
        return MyChampionshipClubRatingSerializer(ratings, many=True, context=self.context).data
    
    def get_join_request_status(self, obj):
        user = self.context["request"].user
        if user.id == obj.organizer.id:
            return "accepted"
        club_to_championship_request = ClubToChampionshipRequest.objects.filter(club__admin_id=user.id, championship_id=obj.id).first()
        if club_to_championship_request:
            return club_to_championship_request.status
        return "initial"

class ChampionshipSerializer(serializers.ModelSerializer):
    region = RegionSerializer(read_only=True)
    town = TownSerializer(read_only=True)
    join_request_status = serializers.SerializerMethodField()
    class Meta:
        model = Championship
        fields = (
            'id',
            'region',
            'town',
            'name',
            'logo_url',
            'status',
            'join_request_status'
        )


    def get_join_request_status(self, obj):
        user = self.context["request"].user
        if user.id == obj.organizer.id:
            return "accepted"
        club_to_championship_request = ClubToChampionshipRequest.objects.filter(club__admin_id=user.id, championship_id=obj.id, club__championships__id=obj.id).first()
        if club_to_championship_request:
            return club_to_championship_request.status
        return "initial"

class ChampionshipUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Championship
        fields = (
            "id",
            "region",
            "town",
            "name",
            "description",
            "format",
            "logo_url",
            "start_date",
            "end_date",
            "status"
        )


class ChampionshipCreateSerializer(serializers.Serializer):
    region = serializers.IntegerField(required=False)
    town = serializers.IntegerField(required=False)
    name = serializers.CharField(required=True)
    description = serializers.CharField(required=False, allow_blank=True)
    format = serializers.ChoiceField(choices=CHAMPIONSHIP_FORMAT_CHOICES, required=True)
    logo_id = serializers.IntegerField(required=False)
    logo_url = serializers.ImageField(required=False)
    start_date = serializers.DateField(required=True)
    end_date = serializers.DateField(required=True)

class ChampionshipDetailSerializer(serializers.ModelSerializer):
    organizer = UserSerializer(read_only=True)
    region = RegionSerializer(read_only=True)
    town = TownSerializer(read_only=True)
    join_request_status = serializers.SerializerMethodField()

    class Meta:
        model = Championship
        fields = (
            'id',
            'organizer',
            'region',
            'town',
            'name',
            'description',
            'logo_url',
            'join_request_status',
            'format',
            'start_date',
            'end_date',
            'status'
        )

    def get_join_request_status(self, obj):
        user = self.context["request"].user
        if user.id == obj.organizer.id:
            return "accepted"
        club_to_championship_request = ClubToChampionshipRequest.objects.filter(club__admin_id=user.id, championship_id=obj.id).first()
        if club_to_championship_request:
            return club_to_championship_request.status
        return "initial"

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
    region_id = serializers.IntegerField(
        required=False,
    )
    status = serializers.ChoiceField(
        choices=TOURNAMENT_STATUS_CHOICES,
        required=False
    )

class ClubSerializer(serializers.ModelSerializer):
    town = TownSerializer(read_only=True)
    region = RegionSerializer(read_only=True)
    user_position = serializers.SerializerMethodField()
    join_request_status = serializers.SerializerMethodField()

    class Meta:
        model = Club
        fields = (
            'id',
            'user_position',
            'name',
            'town',
            'region',
            'logo_url',
            'join_request_status',
            'description',
            'rating'
        )
        

    def get_user_position(self, obj):
        user = self.context["request"].user
        return getattr(user, "field_position", None)
    
    def get_join_request_status(self, obj):
        user = self.context["request"].user
        if user.id == obj.admin.id:
            return "accepted"
        user_to_club_request = UserToClubRequest.objects.filter(user_id=user.id, club_id=obj.id, club__members__id=user.id).first()
        if user_to_club_request:
            return user_to_club_request.status
        return "initial"
    
class ChampionshipAdminClubSerializer(serializers.ModelSerializer):
    class Meta:
        model = Club
        fields = (
            "id",
            "name"
        )
    
class ClubUserRemoveSerializer(serializers.Serializer):
    user_id = serializers.IntegerField(required=True)

class ClubChampionshipSerializer(serializers.ModelSerializer):
    clubs_amount = serializers.SerializerMethodField()
    club_position = serializers.SerializerMethodField()
    matches_amount = serializers.SerializerMethodField()
    played_matches = serializers.SerializerMethodField()
    opponent_club = serializers.SerializerMethodField()
    region = RegionSerializer(read_only=True)
    town = TownSerializer(read_only=True)
    class Meta:
        model = Championship
        fields = (
            'id',
            'name',
            'region',
            'town',
            'logo_url',
            'start_date',
            'end_date',
            'status',
            'clubs_amount',
            'club_position',
            'matches_amount',
            'played_matches',
            'opponent_club'
        )

    def get_clubs_amount(self, obj):
        return obj.club_championships.count()
    
    def get_club_position(self, obj):
        club_id = self.context.get("club_id")
        if not club_id:
            return None
        
        position = obj.championship_ratings.filter(club__id=club_id).first()
        return position.position if position else None
    
    def get_matches_amount(self, obj):
        return obj.matches.count()
    
    def get_played_matches(self, obj):
        club_id = self.context.get("club_id")
        if not club_id:
            return None
        
        return obj.matches.filter(Q(host_club__id=club_id) | Q(guest_club__id=club_id), is_completed=True).count()
    
    def get_opponent_club(self, obj):
        request = self.context.get("request")
        club_id = self.context.get("club_id")
        if not club_id:
            return None
        
        match = obj.matches.filter(Q(host_club__id=club_id) | Q(guest_club__id=club_id)).order_by('-match_date').first()
        if not match:
            return None
        return ClubSerializer(match.guest_club, context={"request": request}).data if match.host_club.id == club_id else ClubSerializer(match.host_club, context={"request": request}).data
    

    


class ClubUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Club
        fields = (
            "id",
            "name",
            "town",
            "region",
            "logo_url",
            "description",
            "rating"
        )

class ClubCreateSerializer(serializers.Serializer):
    name = serializers.CharField(required=True, max_length=255)
    town = serializers.IntegerField(required=True)
    region = serializers.IntegerField(required=True)
    logo = serializers.ImageField(required=False)
    logo_id = serializers.IntegerField(required=False)
    description = serializers.CharField(required=False, allow_blank=True, default="")


class ClubDetailSerializer(serializers.ModelSerializer):
    town = TownSerializer(read_only=True)
    region = RegionSerializer(read_only=True)
    admin = UserSerializer(read_only=True)
    user_position = serializers.SerializerMethodField()
    join_request_status = serializers.SerializerMethodField()


    class Meta:
        model = Club
        fields = (
            'id',
            'admin',
            'name',
            'user_position',
            'town',
            'region',
            'logo_url',
            'description',
            'rating',
            'join_request_status'
        )

    def get_user_position(self, obj):
        user = self.context["request"].user
        if obj.members.filter(id=user.id).exists():
            return getattr(user, "field_position", None)
        
    def get_join_request_status(self, obj):
        user = self.context["request"].user
        if user.id == obj.admin.id:
            return "accepted"
        user_to_club_request = UserToClubRequest.objects.filter(user_id=user.id, club_id=obj.id, club__members__id=user.id).first()
        if user_to_club_request:
            return user_to_club_request.status
        return "initial"
        
        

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
            'stadium',
            'host_team_score',
            'guest_team_score',
            'yellow_card_players',
            'red_card_players',
            'is_completed'
        )

class MatchDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Match
        fields = (
            "id",
            "host_club",
            "guest_club",
            "match_date",
            "stadium",
            "is_completed"
        )

class MatchNearbySerializer(serializers.ModelSerializer):
    host_club = ClubSerializer(read_only=True)
    guest_club = ClubSerializer(read_only=True)

    class Meta:
        model = Match
        fields = (
            'id',
            'host_club',
            'guest_club',
            'match_date'
        )

class MatchCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Match
        fields = (
            'id',
            'host_club',
            'guest_club',
            'championship',
            'match_date',
            'stadium',
        )


class MatchUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Match
        fields = (
            "id",
            "host_club",
            "guest_club",
            "match_date",
            "stadium",
            "is_completed"
        )

class MatchResultUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Match
        fields = (
            "id",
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
            'stadium',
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

class RequestsUpdateSerializer(serializers.Serializer):
    accepted = serializers.BooleanField(required=True)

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


class ClubToChampionshipRequestCreateSwaggerSerializer(serializers.Serializer):
    club_id = serializers.IntegerField(required=True, help_text="ID of the club to join the championship")

class ClubToChampionshipRequestCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClubToChampionshipRequest
        fields = (
            "id",
            "club",
            "championship"
        )

class MatchDateChangeRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = MatchDateChangeRequest
        fields = (
            "id",
            "match",
            "club",
            "requested_date",
            "status",
            "created_at",
        )

class MatchDateChangeRequestCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = MatchDateChangeRequest
        fields = (
            "id",
            "match",
            "club",
            "requested_date"
        )


class ClubsParamSerializer(PaginationSerializer):
    q = serializers.CharField(
        required=False,
    )
    sortBy = serializers.CharField(
        required=False,
    )
    region_id = serializers.IntegerField(
        required=False,
    )

    def validate(self, attrs):
        super().validate(attrs)
        if attrs.get('rating') is not None and attrs['rating'] < 0:
            raise CustomApiException(ErrorCodes.INVALID_INPUT, message="Raating must be a positive number")
        return attrs