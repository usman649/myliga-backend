from django.urls import path
from .views import MerchantAPIView


urlpatterns = [
    path('payment/', MerchantAPIView.as_view()),
]