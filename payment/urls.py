from django.urls import path
from .views import MerchantAPIView,MerchantViewSet


urlpatterns = [
    path('', MerchantAPIView.as_view()),
    path('check/perform/',MerchantViewSet.as_view({'post':'check_perform',})),

]