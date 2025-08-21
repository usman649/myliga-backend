from rest_framework.viewsets import ViewSet
from rest_framework import status
from rest_framework.response import Response
from .models import Championship, Match, Club, ClubRating, ChampionshipFormat, UserToClubRequest, ClubToChampionshipRequest, MatchDateChangeRequest
from drf_yasg.utils import swagger_auto_schema
from .serializers import ChampionshipSerializer, MatchDateChangeRequestSerializer
from exceptions.error_exceptions import CustomApiException
from exceptions.error_messages import ErrorCodes
from drf_yasg import openapi
from .serializers import ClubsParamSerializer
from .paginations.get_clubs import get_clubs_paginator
from .paginations.get_members import get_members_paginator
from .paginations.get_championships import get_championships_paginator
from .paginations.get_matches import get_matches_paginator
from .paginations.get_championship_clubs import get_championship_clubs_paginator
from .paginations.get_club_championships import get_club_championships_paginator
from .paginations.get_my_championships import get_my_championships_paginator
from django.db.models import Q
from authentication.models import User
from authentication.serializers import UserSerializer
from base.serializers import PaginationSerializer
from base.models import Logo, ChampionshipLogo
from .serializers import ClubSerializer, ClubDetailSerializer, ClubCreateSerializer, ChampionshipsParamSerializer, ChampionshipDetailSerializer, \
    ChampionshipCreateSerializer, MatchSerializer, MatchParamSerializer, ClubChampionshipParamSerializer, ClubMatchSerializer, ChampionshipUpdateSerializer, ChampionshipMatchParamSerializer, MatchUpdateSerializer, ChampionshipFormatSerializer, ChampionshipClubSerializer, \
    ChampionshipClubRatingTableSerializer, UserToClubRequestSerializer, ClubToChampionshipRequestSerializer, UserToClubRequestCreateSerializer, ClubToChampionshipRequestCreateSerializer, \
    ClubUpdateSerializer, RequestsUpdateSerializer, MatchCreateSerializer, UserToClubRequestCreateSerializer, ClubToChampionshipRequestCreateSwaggerSerializer, MyChampionshipSerializer, MatchNearbySerializer, \
    ClubUserRemoveSerializer, ChampionshipClubRemoveSerializer, ChampionshipAdminClubSerializer, MatchResultUpdateSerializer, MatchDetailSerializer


class ChampionshipViewSet(ViewSet):
    @swagger_auto_schema(
        operation_summary="Championship user role",
        operation_description="Championship user role",
        responses={200: ClubSerializer()},
        tags=["Championship"]
    )
    def championship_user_role(self, request, pk):
        championship = Championship.objects.filter(id=pk).first()
        if not championship:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND, message="Championship not found")
        
        if championship.organizer.id == request.user.id:
            return Response(data={"role": "organizer", "ok": True}, status=status.HTTP_200_OK)
        
        elif championship.club_championships.filter(members__id=request.user.id).exists():
            return Response(data={"role": "member", "ok": True}, status=status.HTTP_200_OK)
        
        return Response(data={"role": "guest", "ok": True}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
            operation_summary="Club to championship requests list",
            operation_description="Club to championship requests list",
            responses={200: ClubToChampionshipRequestSerializer(many=True)},
            tags=["Championship"]
    )
    def club_to_championship_requests(self, request, pk):
        requests = ClubToChampionshipRequest.objects.filter(championship_id=pk, status="pending")
        serializer = ClubToChampionshipRequestSerializer(requests, many=True, context={"request": request})
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
            operation_summary="Championship admin clubs",
            operation_description="Championship admin clubs",
            responses={200: ChampionshipAdminClubSerializer(many=True)},
            tags=["Championship"]
    )
    def championship_admin_clubs(self, request, pk):
        club = Club.objects.filter(admin_id=request.user.id, championships__id=pk)
        serializer = ChampionshipAdminClubSerializer(club, many=True, context={"request": request})
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_200_OK)

    #TODO: need to optimize it with subquery or something else
    @swagger_auto_schema(
            operation_summary="Championship club leave",
            operation_description="Championship club leave",
            request_body=ChampionshipClubRemoveSerializer(),
            responses={204: None},
            tags=["Championship"]
    )
    def championship_club_leave(self, request, pk):
        serializer = ChampionshipClubRemoveSerializer(data=request.data, context={"request": request})
        if not serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=serializer.errors)
        
        championship = Championship.objects.filter(id=pk, club_championships__admin_id=request.user.id, club_championships__id=serializer.validated_data.get("club_id")).first()
        if not championship:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND, message="Championship not found or you are not admin of the club that you try to leave")
        
        championship.club_championships.remove(serializer.validated_data.get("club_id"))

        matches = Match.objects.filter(Q(host_club_id=serializer.validated_data.get("club_id")) | Q(guest_club_id=serializer.validated_data.get("club_id")), championship_id=pk)
        matches.delete()

        club_rating = ClubRating.objects.filter(championship_id=pk, club_id=serializer.validated_data.get("club_id")).first()
        club_rating.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)



    #TODO: need to optimize delete process with subquery or something else after release of the project
    @swagger_auto_schema(
            operation_summary="Championship club remove",
            operation_description="Championship club remove",
            request_body=ChampionshipClubRemoveSerializer(),
            responses={204: None},
            tags=["Championship"]
    )
    def championship_club_remove(self, request, pk):
        serializer = ChampionshipClubRemoveSerializer(data=request.data, context={"request": request})
        if not serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=serializer.errors)
        
        championship = Championship.objects.filter(id=pk, organizer_id=request.user.id, club_championships__id=serializer.validated_data.get("club_id")).first()
        if not championship:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND, message="Championship not found or you are not the organizer")
        
        championship.club_championships.remove(serializer.validated_data.get("club_id"))
        
        matches = Match.objects.filter(Q(host_club_id=serializer.validated_data.get("club_id")) | Q(guest_club_id=serializer.validated_data.get("club_id")), championship_id=pk)
        matches.delete()

        club_rating = ClubRating.objects.filter(championship_id=pk, club_id=serializer.validated_data.get("club_id")).first()
        club_rating.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


    @swagger_auto_schema(
            operation_summary="Club to championship request accept",
            operation_description="Club to championship request accept",
            request_body=RequestsUpdateSerializer(),
            responses={202: RequestsUpdateSerializer()},
            tags=["Championship"]
    )
    def club_to_championship_request_update(self, request, pk):
        data = request.data
        club_to_championship_request = ClubToChampionshipRequest.objects.filter(id=pk, championship__organizer_id=request.user.id).first()
        if not club_to_championship_request:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND)
        
        serializer = RequestsUpdateSerializer(data=data, context={"request": request})
        if not serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=serializer.errors)

        statuses = {
            True: "accepted",
            False: "rejected"
        }.get(serializer.validated_data.get("accepted"))
        if statuses == "accepted":
            championship = club_to_championship_request.championship
            club = club_to_championship_request.club
            club.championships.add(championship)
            club.save()

            ClubRating.objects.create(
                club=club,
                championship=championship
            )

        club_to_championship_request.status = statuses
        club_to_championship_request.save()
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_202_ACCEPTED)

    @swagger_auto_schema(
        operation_summary="Club to championship request create",
        operation_description="Club to championship request create",
        request_body=ClubToChampionshipRequestCreateSwaggerSerializer(),
        responses={201: ClubToChampionshipRequestCreateSerializer()},
        tags=["Championship"]
    )
    def club_to_championship_request(self, request, pk):
        body_serializer = ClubToChampionshipRequestCreateSwaggerSerializer(data=request.data)
        if not body_serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=body_serializer.errors)
        
        club = Club.objects.filter(id=body_serializer.validated_data.get("club_id"), admin_id=request.user.id).first()
        if not club:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND, message="Club not found or you are not the admin of this club")
        
        data = {
            "club": body_serializer.validated_data.get("club_id"),
            "championship": pk
        }
        serializer = ClubToChampionshipRequestCreateSerializer(data=data, context={"request": request})
        if not serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=serializer.errors)
        
        serializer.save()
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_201_CREATED)
    
    @swagger_auto_schema(
        operation_summary="Match create",
        operation_description="Match create",
        request_body=MatchCreateSerializer(),
        responses={201: MatchCreateSerializer()},
        tags=["Championship"]
    )
    def create_match(self, request, pk):
        championship = Championship.objects.filter(id=pk, organizer_id=request.user.id).first()
        if not championship:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND, message="Championship not found")
        
        data = request.data
        data["championship"] = pk
        serializer = MatchCreateSerializer(data=data, context={"request": request})
        if not serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=serializer.errors)
        
        clubs_check = championship.club_championships.filter(Q(id=serializer.validated_data.get("host_club").id) | Q(id=serializer.validated_data.get("guest_club").id))
        if clubs_check.count() != 2:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND, message="Clubs not found in this championship")

        serializer.save()
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_201_CREATED)

    @swagger_auto_schema(
            operation_summary="Championship clubs",
            operation_description="Championship clubs",
            manual_parameters=[
                openapi.Parameter(
                    name='page', in_=openapi.IN_QUERY, description='Page', type=openapi.TYPE_INTEGER),
                openapi.Parameter(
                    name='page_size', in_=openapi.IN_QUERY, description='Page size', type=openapi.TYPE_INTEGER),
            ],
            responses={200: ChampionshipClubSerializer(many=True)},
            tags=["Championship"]
    )
    def championship_clubs(self, request, pk):
        params = request.query_params
        param_serializer = PaginationSerializer(data=params, context={"request": request})
        if not param_serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=param_serializer.errors)
        
        club_rating = ClubRating.objects.filter(championship_id=pk)
        return Response(data={"result": get_championship_clubs_paginator(response_data=club_rating,
                                                                    page=param_serializer.validated_data.get("page"),
                                                                    page_size=param_serializer.validated_data.get("page_size"),
                                                                    context={"request": request}), "ok": True}, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
            operation_summary="Chapionship clubs table",
            operation_description="Chapionship clubs table",
            responses={200: ChampionshipClubRatingTableSerializer(many=True)},
            tags=["Championship"]
    )
    def championship_clubs_table(self, request, pk):
        championship_table = ClubRating.objects.filter(championship_id=pk)
        serializer = ChampionshipClubRatingTableSerializer(championship_table, many=True, context={"request": request})
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_200_OK)


    @swagger_auto_schema(
            operation_summary="Championship format",
            operation_description="Championship format",
            manual_parameters=[
            openapi.Parameter(
                name='name', in_=openapi.IN_QUERY, description='Championship format name', type=openapi.TYPE_STRING)
            ],
            responses={200: ChampionshipFormatSerializer()},
            tags=["Championship"]
    )
    def chamionship_format(self, request):
        name = request.query_params.get("name")
        championship_format = ChampionshipFormat.objects.filter(name=name).first()
        serializer = ChampionshipFormatSerializer(championship_format, context={"request": request})
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
            operation_summary="Championship matches",
            operation_description="Championship matches",
            manual_parameters=[
            openapi.Parameter(
                name='page', in_=openapi.IN_QUERY, description='Page', type=openapi.TYPE_INTEGER),
            openapi.Parameter(
                name='page_size', in_=openapi.IN_QUERY, description='Page size', type=openapi.TYPE_INTEGER),
            openapi.Parameter(
                name='status', in_=openapi.IN_QUERY, description='Match status', type=openapi.TYPE_BOOLEAN),
            ],
            responses={200: MatchSerializer(many=True)},
            tags=["Championship"]
    )
    def championship_matches(self, request, pk):
        params = request.query_params
        param_serializer = ChampionshipMatchParamSerializer(data=params, context={"request": request})
        if not param_serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=param_serializer.errors)
        
        filters = Q()
        if param_serializer.validated_data.get("status"):
            filters &= Q(is_completed=param_serializer.validated_data.get("status"))
        
        matches = Match.objects.filter(filters, championship_id=pk)
        return Response(data={"result": get_matches_paginator(response_data=matches, 
                                                                    page=param_serializer.validated_data.get("page"),
                                                                    page_size=param_serializer.validated_data.get("page_size"),
                                                                    context={"request": request}), "ok": True}, status=status.HTTP_200_OK)


    @swagger_auto_schema(
            operation_summary="My championships",
            operation_description="My championships",
            manual_parameters=[
                openapi.Parameter(
                    name='page', in_=openapi.IN_QUERY, description='Page', type=openapi.TYPE_INTEGER),
                openapi.Parameter(
                    name='page_size', in_=openapi.IN_QUERY, description='Page size', type=openapi.TYPE_INTEGER),
            ],
            responses={200: MyChampionshipSerializer (many=True)},
            tags=["Championship"]
    )
    def my_championships(self, request):
        params = request.query_params
        param_serializer = PaginationSerializer(data=params, context={"request": request})
        if not param_serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=param_serializer.errors)
        
        championships = Championship.objects.filter(Q(organizer=request.user.id) | Q(club_championships__members__id=request.user.id)).distinct()
        return Response(data={"result": get_my_championships_paginator(response_data=championships,
                                                                    page=param_serializer.validated_data.get("page"),
                                                                    page_size=param_serializer.validated_data.get("page_size"),
                                                                    context={"request": request}), "ok": True}, status=status.HTTP_200_OK)
    

    @swagger_auto_schema(
            operation_summary="Create championship",
            operation_description="Create championship",
            request_body=ChampionshipCreateSerializer(),
            responses={201: ChampionshipSerializer()},
            tags=["Championship"]
    )
    def create_championship(self, request):
        data = request.data
        serializer = ChampionshipCreateSerializer(data=data, context={"request": request})
        if not serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=serializer.errors)

        if not serializer.validated_data.get("logo_id"):
            championship_create = Championship.objects.create(
                organizer=request.user,
                name=serializer.validated_data.get("name"),
                region_id=serializer.validated_data.get("region"),
                town_id=serializer.validated_data.get("town"),
                description=serializer.validated_data.get("description"),
                format=serializer.validated_data.get("format"),
                logo_url=serializer.validated_data.get("logo_url"),
                start_date=serializer.validated_data.get("start_date"),
                end_date=serializer.validated_data.get("end_date"),

            )
        
        else:
            logo = ChampionshipLogo.objects.filter(id=serializer.validated_data.get("logo_id")).first()
            if not logo:
                raise CustomApiException(error_code=ErrorCodes.NOT_FOUND, message="Logo not found")
            
            championship_create = Championship.objects.create(
                organizer=request.user,
                name=serializer.validated_data.get("name"),
                region_id=serializer.validated_data.get("region"),
                town_id=serializer.validated_data.get("town"),
                description=serializer.validated_data.get("description"),
                format=serializer.validated_data.get("format"),
                logo_url=logo.image,
                start_date=serializer.validated_data.get("start_date"),
                end_date=serializer.validated_data.get("end_date"),
            )
        championship_serializer = ChampionshipSerializer(championship_create, context={"request": request})
        return Response(data={"result": championship_serializer.data, "ok": True}, status=status.HTTP_201_CREATED)
    
    @swagger_auto_schema(
            operation_summary="Update championship",
            operation_description="Update championship",
            request_body=ChampionshipUpdateSerializer(),
            responses={202: ChampionshipUpdateSerializer()},
            tags=["Championship"]
    )
    def update_championship(self, request, pk):
        data=request.data
        championship = Championship.objects.filter(id=pk, organizer_id=request.user.id).first()
        if not championship:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND)
        
        serializer = ChampionshipUpdateSerializer(championship, data=data, partial=True, context={"request": request})
        if not serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=serializer.errors)
        
        serializer.save()
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_202_ACCEPTED)


    
    @swagger_auto_schema(
        operation_summary="Championships list",
        operation_description="Championships list",
        manual_parameters=[
            openapi.Parameter(
                name='page', in_=openapi.IN_QUERY, description='Page', type=openapi.TYPE_INTEGER),
            openapi.Parameter(
                name='page_size', in_=openapi.IN_QUERY, description='Page size', type=openapi.TYPE_INTEGER),
            openapi.Parameter(
                name='q', in_=openapi.IN_QUERY, description='Search query', type=openapi.TYPE_STRING),
            openapi.Parameter(
                name='region_id', in_=openapi.IN_QUERY, description='Id of the region', type=openapi.TYPE_INTEGER),
            openapi.Parameter(
                name='status', in_=openapi.IN_QUERY, description='Status', type=openapi.TYPE_STRING),
        ],
        responses={200: ChampionshipSerializer(many=True)},
        tags=["Championship"]
    )
    def list_championships(self, request):
        param_serializer = ChampionshipsParamSerializer(data=request.query_params, context={"request": request})
        if not param_serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=param_serializer.errors)
        
        filters = Q()
        if param_serializer.validated_data.get("q"):
            filters &= Q(name__icontains=param_serializer.validated_data.get("q"))

        if param_serializer.validated_data.get("region_id"):
            filters &= Q(region__id=param_serializer.validated_data.get("region_id"))

        if param_serializer.validated_data.get("status"):
            filters &= Q(status=param_serializer.validated_data.get("status"))

        championships = Championship.objects.filter(filters)
        return Response(data={"result": get_championships_paginator(response_data=championships,
                                                            page=param_serializer.validated_data.get("page"),
                                                            page_size=param_serializer.validated_data.get("page_size"),
                                                            context={"request": request}), "ok": True}, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
        operation_summary="Championship details",
        operation_description="Championship details",
        responses={200: ChampionshipDetailSerializer()},
        tags=["Championship"]
    )
    def championship_details(self, request, pk):
        championship = Championship.objects.filter(id=pk).first()
        if not championship:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND, message="Championship not found")
        
        serializer = ChampionshipDetailSerializer(championship, context={"request": request})
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_200_OK)
    

class ClubViewSet(ViewSet):
    @swagger_auto_schema(
            operation_summary="User club role",
            operation_description="User club role",
            responses={200: openapi.Response(description="User role in club", examples={"role": "admin"})},
            tags=["Club"]
    )
    def club_user_role(self, request, pk):
        club = Club.objects.filter(id=pk).first()
        if not club:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND, message="Club not found")
        
        if request.user.id == club.admin.id:
            return Response(data={"role": "admin", "ok": True}, status=status.HTTP_200_OK)
        
        elif club.members.filter(id=request.user.id).exists():
            return Response(data={"role": "member", "ok": True}, status=status.HTTP_200_OK)

        return Response(data={"role": "guest", "ok": True}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
            operation_summary="User to club requests",
            operation_description="User to club requests",
            responses={200: UserToClubRequestSerializer(many=True)},
            tags=["Club"]
    )
    def user_to_club_requests(self, request, pk):
        requests = UserToClubRequest.objects.filter(club_id=pk, status="pending")
        serializer = UserToClubRequestSerializer(requests, many=True, context={"request": request})
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
            operation_summary="Club user remove",
            operation_description="Club user remove",
            request_body=ClubUserRemoveSerializer(),
            responses={204: None},
            tags=["Club"]
    )
    def club_user_remove(self, request, pk):
        serializer = ClubUserRemoveSerializer(data=request.data, context={"request": request})
        if not serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=serializer.errors)
        
        club = Club.objects.filter(id=pk, admin_id=request.user.id, members__id=serializer.validated_data.get("user_id")).first()
        if not club:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND, message="Club not found or you are not the admin of this club or user is not a member of this club")
        
        club.members.remove(serializer.validated_data.get("user_id"))
        return Response(status=status.HTTP_204_NO_CONTENT)
        

    @swagger_auto_schema(
            operation_summary="Club leave",
            operation_description="Club leave",
            responses={204: None},
            tags=["Club"]
    )
    def club_leave(self, request, pk):
        club = Club.objects.filter(id=pk, members__id=request.user.id).first()
        if not club:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND, message="Club not found or you are not a member of this club")
        
        club.members.remove(request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @swagger_auto_schema(
            operation_summary="Admin clubs list",
            operation_description="Admin clubs list",
            manual_parameters=[
            openapi.Parameter(
                name='page', in_=openapi.IN_QUERY, description='Page', type=openapi.TYPE_INTEGER),
            openapi.Parameter(
                name='page_size', in_=openapi.IN_QUERY, description='Page size', type=openapi.TYPE_INTEGER),
            ],
            responses={200: ClubSerializer(many=True)},
            tags=["Club"]
    )
    def admin_clubs_list(self, request):
        params = request.query_params
        param_serializer = PaginationSerializer(data=params, context={"request": request})
        if not param_serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=param_serializer.errors)
        
        clubs = Club.objects.filter(admin_id=request.user.id)
        return Response(data={"result": get_clubs_paginator(response_data=clubs, 
                                                            page=param_serializer.validated_data.get("page"),
                                                            page_size=param_serializer.validated_data.get("page_size"),
                                                            context={"request": request}), "ok": True}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_summary="User to club requeset create",
        operation_description="User to club requeset create",
        request_body=UserToClubRequestCreateSerializer(),
        responses={201: UserToClubRequestCreateSerializer()},
        tags=["Club"]
    )
    def user_to_club_request(self, request, pk):
        user_club_request = UserToClubRequest.objects.filter(user_id=request.user.id, club_id=pk).exclude(status="rejected", club__members__id=request.user.id).first()
        if user_club_request:
            return Response(status=status.HTTP_204_NO_CONTENT)
        
        data = request.data
        data["user"] = request.user.id
        data["club"] = pk
        serializer = UserToClubRequestCreateSerializer(data=data, context={"request": request})
        if not serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=serializer.errors)
        
        serializer.save()
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_201_CREATED)
    
    @swagger_auto_schema(
            operation_summary="User to club request accept",
            operation_description="User to club request accept",
            request_body=RequestsUpdateSerializer(),
            responses={202: RequestsUpdateSerializer()},
            tags=["Club"]
    )
    def user_to_club_request_update(self, request, pk):
        data = request.data
        user_to_club_request = UserToClubRequest.objects.filter(id=pk, club__admin_id=request.user.id).first()
        if not user_to_club_request:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND)
        
        serializer = RequestsUpdateSerializer(data=data, context={"request": request})
        if not serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=serializer.errors)
        
        statuses = {
            True: "accepted",
            False: "rejected"
        }.get(serializer.validated_data.get("accepted"))

        if statuses == "accepted":
            club = user_to_club_request.club
            club.members.add(user_to_club_request.user)
            club.save()
        
        user_to_club_request.status = statuses
        user_to_club_request.save()
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_202_ACCEPTED)
    
    @swagger_auto_schema(
            operation_summary="Club update",
            operation_description="Club update",
            request_body=ClubUpdateSerializer(),
            responses={202: ClubUpdateSerializer()},
            tags=["Club"]
    )
    def club_update(self, request, pk):
        data = request.data
        club = Club.objects.filter(id=pk, admin=request.user.id).first()
        if not club:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND)
        
        serializer = ClubUpdateSerializer(club, data=data, partial=True, context={"request": request})
        if not serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=serializer.errors)
        
        serializer.save()
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_202_ACCEPTED)

    @swagger_auto_schema(
            operation_summary="My clubs",
            operation_description="My clubs",
            manual_parameters=[
            openapi.Parameter(
                name='page', in_=openapi.IN_QUERY, description='Page', type=openapi.TYPE_INTEGER),
            openapi.Parameter(
                name='page_size', in_=openapi.IN_QUERY, description='Page size', type=openapi.TYPE_INTEGER),
            ],
            responses={200: ClubSerializer(many=True)},
            tags=["Club"]
    )
    def my_clubs(self, request):
        params = request.query_params
        param_serializer = PaginationSerializer(data=params, context={"request": request})
        if not param_serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=param_serializer.errors)
        
        clubs = Club.objects.filter(Q(admin_id=request.user.id) | Q(members__id=request.user.id)).distinct()
        return Response(data={"result": get_clubs_paginator(response_data=clubs, 
                                                            page=param_serializer.validated_data.get("page"),
                                                            page_size=param_serializer.validated_data.get("page_size"),
                                                            context={"request": request}), "ok": True}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
            operation_summary="Club championships",
            operation_description="Club championships",
            manual_parameters=[
            openapi.Parameter(
                name='page', in_=openapi.IN_QUERY, description='Page', type=openapi.TYPE_INTEGER),
            openapi.Parameter(
                name='page_size', in_=openapi.IN_QUERY, description='Page size', type=openapi.TYPE_INTEGER),
            openapi.Parameter(
                name='status', in_=openapi.IN_QUERY, description='Match status', type=openapi.TYPE_STRING),
            ],
            responses={200: ChampionshipSerializer(many=True)},
            tags=["Club"]
    )
    def club_championships(self, request, pk):
        params = request.query_params
        param_serializer = ClubChampionshipParamSerializer(data=params, context={"request": request})
        if not param_serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=param_serializer.errors)
        
        filters = Q()
        if param_serializer.validated_data.get("status"):
            filters &= Q(status=param_serializer.validated_data.get("status"))
        
        chamionships = Championship.objects.filter(filters, club_championships__id=pk)
        return Response(data={"result": get_club_championships_paginator(response_data=chamionships, 
                                                                    page=param_serializer.validated_data.get("page"),
                                                                    page_size=param_serializer.validated_data.get("page_size"),
                                                                    context={"request": request, "club_id": pk}), "ok": True}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
            operation_summary="Club matches",
            operation_description="Club matches",
            manual_parameters=[
            openapi.Parameter(
                name='page', in_=openapi.IN_QUERY, description='Page', type=openapi.TYPE_INTEGER),
            openapi.Parameter(
                name='page_size', in_=openapi.IN_QUERY, description='Page size', type=openapi.TYPE_INTEGER),
            openapi.Parameter(
                name='status', in_=openapi.IN_QUERY, description='Match status', type=openapi.TYPE_BOOLEAN),
            ],
            responses={200: ClubMatchSerializer(many=True)},
            tags=["Club"]
    )
    def club_matches(self, request, pk):
        club = Club.objects.filter(id=pk).first()
        if not club:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND, message="Club not found")
        
        params = request.query_params
        param_serializer = MatchParamSerializer(data=params, context={"request": request})
        if not param_serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=param_serializer.errors)
        
        filters = Q()
        if param_serializer.validated_data.get("status"):
            filters &= Q(is_completed=param_serializer.validated_data.get("status"))
        
        matches = Match.objects.filter(Q(host_club_id=pk) | Q(guest_club_id=pk), filters)
        return Response(data={"result": get_matches_paginator(response_data=matches, 
                                                              page=param_serializer.validated_data.get("page"),
                                                              page_size=param_serializer.validated_data.get("page_size"),
                                                              context={"request": request}), "ok": True}, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
            operation_summary="Club memebers",
            operation_description="Club members",
            manual_parameters=[
            openapi.Parameter(
                name='page', in_=openapi.IN_QUERY, description='Page', type=openapi.TYPE_INTEGER),
            openapi.Parameter(
                name='page_size', in_=openapi.IN_QUERY, description='Page size', type=openapi.TYPE_INTEGER),
            ],
            responses={200: UserSerializer(many=True)},
            tags=["Club"]
    )
    def club_members(self, request, pk):
        params = request.query_params
        param_serializer = PaginationSerializer(data=params, context={"request": request})
        if not param_serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=param_serializer.errors)
        
        club = Club.objects.filter(id=pk).first()
        if not club:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND, message="Club not found")
        
        members = User.objects.filter(club_members__id=pk).exclude(id=club.admin.id)
        return Response(data={"result": get_members_paginator(response_data=members, 
                                                              page=param_serializer.validated_data.get("page"),
                                                              page_size=param_serializer.validated_data.get("page_size"),
                                                              context={"request": request}), "ok": True}, status=status.HTTP_200_OK)
    @swagger_auto_schema(
        operation_summary="Clubs list",
        operation_description="Clubs list",
        manual_parameters=[
            openapi.Parameter(
                name='page', in_=openapi.IN_QUERY, description='Page', type=openapi.TYPE_INTEGER),
            openapi.Parameter(
                name='page_size', in_=openapi.IN_QUERY, description='Page size', type=openapi.TYPE_INTEGER),
            openapi.Parameter(
                name='q', in_=openapi.IN_QUERY, description='Search query', type=openapi.TYPE_STRING),
            openapi.Parameter(
                name='sortBy', in_=openapi.IN_QUERY, description='Club rating', type=openapi.TYPE_STRING),
            openapi.Parameter(
                name='region_id', in_=openapi.IN_QUERY, description='Region', type=openapi.TYPE_INTEGER),
        ],
        responses={200: ClubSerializer(many=True)},
        tags=["Club"]
    )
    def list_clubs(self, request):
        param_serializer = ClubsParamSerializer(data=request.query_params, context={"request": request})
        if not param_serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=param_serializer.errors)
        
        filters = Q()
        if param_serializer.validated_data.get("q"):
            filters &= Q(name__icontains=param_serializer.validated_data.get("q"))

        if param_serializer.validated_data.get("region_id"):
            filters &= Q(region__id=param_serializer.validated_data.get("region_id"))
        
        sort_by = {
            "rateAsc": "rating",
            "rateDesc": "-rating",
        }.get(param_serializer.validated_data.get("sortBy"), "-created_at")

        clubs = Club.objects.filter(filters).order_by(sort_by)
        return Response(data={"result": get_clubs_paginator(response_data=clubs,
                                                            page=param_serializer.validated_data.get("page"),
                                                            page_size=param_serializer.validated_data.get("page_size"),
                                                            context={"request": request}), "ok": True}, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
        operation_summary="Club details",
        operation_description="Club details",
        responses={200: ClubDetailSerializer()},
        tags=["Club"]
    )
    def club_details(self, request, pk):
        club = Club.objects.filter(id=pk).first()
        if not club:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND, message="Club not found")
        
        serializer = ClubDetailSerializer(club, context={"request": request})
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
        operation_summary="Create club",
        operation_description="Create club",
        request_body=ClubCreateSerializer(),
        responses={201: ClubSerializer()},
        tags=["Club"]
    )
    def create_club(self, request):
        data = request.data
        serializer = ClubCreateSerializer(data=data, context={"request": request})
        if not serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=serializer.errors)

        if not serializer.validated_data.get("logo_id"):
            club_create = Club.objects.create(
                admin=request.user,
                name=serializer.validated_data.get("name"),
                region_id=serializer.validated_data.get("region"),
                town_id=serializer.validated_data.get("town"),
                description=serializer.validated_data.get("description"),
                logo_url = serializer.validated_data.get("logo"),
            ).members.add(request.user)
        else:
            logo = Logo.objects.filter(id=serializer.validated_data.get("logo_id")).first()
            if not logo:
                raise CustomApiException(error_code=ErrorCodes.NOT_FOUND, message="Logo not found")
            
            club_create = Club.objects.create(
                admin=request.user,
                name=serializer.validated_data.get("name"),
                region_id=serializer.validated_data.get("region"),
                town_id=serializer.validated_data.get("town"),
                description=serializer.validated_data.get("description"),
                logo_url = logo.image,
            ).members.add(request.user)

        club_serializer = ClubSerializer(club_create, context={"request": request})
        return Response(data={"result": club_serializer.data, "ok": True}, status=status.HTTP_201_CREATED)

class MatchViewSet(ViewSet):
    @swagger_auto_schema(
            operation_summary="Match detail",
            operation_description="Match detail",
            responses={200: MatchDetailSerializer()},
            tags=["Match"]
    )
    def match_detail(self, request, pk):
        match = Match.objects.filter(id=pk).first()
        if not match:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND, message="Match not found")
        
        serializer = MatchDetailSerializer(match, context={"request": request})
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
        operation_summary="Nearby match",
        operation_description="Nearby match",
        responses={200: MatchNearbySerializer()},
        tags=["Match"]
    )
    def nearby_match(self, request):
        match = Match.objects.filter(Q(host_club__members__id=request.user.id) | Q(guest_club__members__id=request.user.id)).exclude(is_completed=True).order_by("match_date").first()
        if not match:
            return Response(data={"result": None, "ok": True}, status=status.HTTP_200_OK)
        
        serializer = MatchNearbySerializer(match, context={"request": request})
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
        operation_summary="Update match",
        operation_description="Update match",
        request_body=MatchUpdateSerializer(),
        responses={202: MatchUpdateSerializer()},
        tags=["Match"]
    )
    def update_match(self, request, pk):
        data = request.data
        match = Match.objects.filter(id=pk, championship__organizer_id=request.user.id).first()
        if not match:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND)
        
        serializer = MatchUpdateSerializer(match, data=data, partial=True, context={"request": request})
        if not serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=serializer.errors)
        
        serializer.save()
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_202_ACCEPTED)
    
    @swagger_auto_schema(
        operation_summary="Match results update",
        operation_description="Match results update",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=["host_team_score", "guest_team_score"],
            properties={
                "host_team_score": openapi.Schema(type=openapi.TYPE_NUMBER, description="Host team score"),
                "guest_team_score": openapi.Schema(type=openapi.TYPE_NUMBER, description="Guest team score"),
            },
        ),
        responses={200: MatchSerializer()},
        tags=["Match"]
    )
    def update_match_result(self, request, pk):
        data = request.data
        match = Match.objects.filter(id=pk, championship__organizer_id=request.user.id).first()
        if not match:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND, message="Match not found or you are not the organizer of this match")
        
        data["is_completed"] = True
        serializer = MatchResultUpdateSerializer(match, data=data, partial=True, context={"request": request})
        if not serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=serializer.errors)
        
        serializer.save()
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
        operation_summary="Create match date change request",
        operation_description="Create a request to change the match date by club admin",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=["requested_date"],
            properties={
                "requested_date": openapi.Schema(type=openapi.FORMAT_DATE, description="New proposed date"),
            },
        ),
        responses={201: MatchDateChangeRequestSerializer()},
        tags=["Match"]
    )
    def create_match_date_change_request(self, request, pk):
        data = request.data
        match = Match.objects.filter(id=pk).first()
        if not match:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND, message="Match not found")
        
        club_admin_ids = [match.host_club.admin_id, match.guest_club.admin_id]
        if request.user.id not in club_admin_ids:
            raise CustomApiException(error_code=ErrorCodes.FORBIDDEN, message="You are not authorized to request a date change for this match")
        
        club = None
        if match.host_club.admin_id == request.user.id:
            club = match.host_club
        elif match.guest_club.admin_id == request.user.id:
            club = match.guest_club
        
        data["match"] = pk
        data["club"] = club.id
        
        serializer = MatchDateChangeRequestSerializer(data=data, context={"request": request})
        if not serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=serializer.errors)
        
        serializer.save()
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_201_CREATED)
    
    @swagger_auto_schema(
        operation_summary="Update match date change request",
        operation_description="Update match date change request",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=["status"],
            properties={
                "status": openapi.Schema(type=openapi.FORMAT_DATE, description="Match date change request status"),
            },
        ),
        responses={200: MatchDateChangeRequestSerializer()},
        tags=["Match"]
    )
    def update_match_date_change_request(self, request, pk):
        data = request.data
        match_date_change_request = MatchDateChangeRequest.objects.filter(id=pk).first()
        if not match_date_change_request:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND, message="Match date change request not found")
        
        if not match_date_change_request.match.championship.organizer.id == request.user.id:
            raise CustomApiException(error_code=ErrorCodes.FORBIDDEN)
        
        serializer = MatchDateChangeRequestSerializer(match_date_change_request, data=data, partial=True, context={"request": request})
        if not serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=serializer.errors)
        
        serializer.save()
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_200_OK)

    
    # @swagger_auto_schema(
    #     operation_summary="List match date change requests for a match",
    #     operation_description="List all date change requests for a match, accessible by championship organizer",
    #     responses={200: MatchDateChangeRequestSerializer(many=True)},
    #     tags=["Match"]
    # )
    # def list_match_date_change_requests(self, request, pk):
    #     match = Match.objects.filter(id=pk).first()
    #     if not match:
    #         raise CustomApiException(error_code=ErrorCodes.NOT_FOUND, message="Match not found")
        
    #     if match.championship.organizer_id != request.user.id:
    #         raise CustomApiException(error_code=ErrorCodes.PERMISSION_DENIED, message="You are not authorized to view these requests")
        
    #     requests = MatchDateChangeRequest.objects.filter(match=match)
    #     serializer = MatchDateChangeRequestSerializer(requests, many=True, context={"request": request})
    #     return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_200_OK)
    



            


