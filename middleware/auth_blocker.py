from django.utils.deprecation import MiddlewareMixin
from django.http import JsonResponse
from utils.get_user_token import validate_token

class IsAuthenticatedMiddleware(MiddlewareMixin):
    def process_view(self, request, callback, callback_args, callback_kwargs):
        if self.is_blocked(request):
            payload = validate_token(request)
            if not payload:
                return JsonResponse(
                    data={'result': '', 'error': 'Unauthorized access', 'ok': False},
                    status=401
                )
        return None

    @staticmethod
    def is_blocked(request):
        blocked_view_names = {
            "auth_me",
            "list_news",
            "news_detail",
            "list_logo",
            "regions_list",
            "towns_list",
            "club_get_create",
            "club_actions",
            "championship_actions",
            "championship_detail",
            "club_members",
            "club_matches",
            "club_championships",
            "my_clubs",
            "my_championships",
            "nearby_match",
            "championship_matches",
            "update_match",
            "chamionship_format",
            "championship_clubs",
            "championship_clubs_table",
            "notifications_list",
            "uset_to_club_request",
            "club_to_championship_request",
            "user_to_club_request_update",
            "club_to_championship_request_update",
            "admin_clubs_list",
            "club_leave",
            "club_user_remove",
            "championship_club_remove",
            "championship_club_leave",
            "championship_admin_clubs",
            "club_to_championship_requests",
            "user_to_club_requests",
            "update_match_result",
            "match_date_change_requests",
            "update_match_date_change_request",
            "club_user_role",
            "championship_user_role",
            "fcm_token"
        }

        match = request.resolver_match
        return match and match.view_name in blocked_view_names
