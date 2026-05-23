from django.urls import path
from .views import MerchantAPIView


urlpatterns = [
    path('', MerchantAPIView.as_view()),

]