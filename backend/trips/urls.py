from django.urls import path
from . import views

urlpatterns = [
    path('cities/', views.city_list),
    path('itineraries/', views.create_itinerary),
    path('trips/', views.trip_list),
    path('trips/<int:pk>/', views.trip_detail),
]